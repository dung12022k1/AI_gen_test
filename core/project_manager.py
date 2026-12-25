"""Flexible Multi-Project Manager with dedicated per-project YAML manifest & 3-source ingestion."""

from __future__ import annotations

from pathlib import Path
import re
from typing import Any, Callable
import uuid

import yaml

from core.figma_connector import fetch_figma_url, ingest_figma_offline_file
from core.ingestion import (
    SRS_EXTENSIONS,
    SYSTEM_DESIGN_EXTENSIONS,
    ingest_document,
)
from core.schemas import (
    AnchoredBlock,
    FigmaAccessReport,
    FigmaSourceConfig,
    GenerationSettings,
    MobileTechnicalContext,
    MultiSourceSnapshot,
    ProjectConfig,
    SourceInspectionItem,
    utc_now_iso,
)


def slugify_project_name(name: str) -> str:
    """Convert human project name into safe filesystem directory slug."""
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", name.strip().lower()).strip("-")
    return slug or f"project-{uuid.uuid4().hex[:6]}"


class ProjectManager:
    """Manages multiple independent QA projects, each with its own project.yaml & source folders."""

    def __init__(self, projects_root: str | Path = "projects") -> None:
        self.projects_root = Path(projects_root)
        self.projects_root.mkdir(parents=True, exist_ok=True)

    def project_dir(self, project_id: str) -> Path:
        return self.projects_root / project_id

    def config_path(self, project_id: str) -> Path:
        return self.project_dir(project_id) / "project.yaml"

    def list_projects(self) -> list[ProjectConfig]:
        """List all projects that have a valid project.yaml."""
        out: list[ProjectConfig] = []
        if not self.projects_root.exists():
            return out
        for child in sorted(self.projects_root.iterdir()):
            cfg_file = child / "project.yaml"
            if child.is_dir() and cfg_file.exists():
                out.append(self.load_project(child.name))
        return out

    def create_project(
        self,
        *,
        name: str,
        project_id: str | None = None,
        description: str = "",
        app_type: str = "Mobile App",
        mobile_context: MobileTechnicalContext | None = None,
        generation_settings: GenerationSettings | None = None,
    ) -> ProjectConfig:
        """Create a new project directory with dedicated project.yaml & srs/system-design/figma subfolders."""
        pid = slugify_project_name(project_id or name)
        pdir = self.project_dir(pid)
        if (pdir / "project.yaml").exists():
            raise ValueError(f"Project '{pid}' already exists.")

        for sub in ("srs", "system-design", "figma"):
            (pdir / sub).mkdir(parents=True, exist_ok=True)

        cfg = ProjectConfig(
            project_id=pid,
            name=name.strip(),
            description=description.strip(),
            app_type=app_type,  # type: ignore[arg-type]
            mobile_context=mobile_context or MobileTechnicalContext(),
            generation_settings=generation_settings or GenerationSettings(),
        )
        self.save_project(cfg)
        return cfg

    def load_project(self, project_id: str) -> ProjectConfig:
        """Load dedicated project.yaml for project_id."""
        cfg_file = self.config_path(project_id)
        if not cfg_file.exists():
            raise FileNotFoundError(f"Project config not found: {cfg_file}")
        data = yaml.safe_load(cfg_file.read_text(encoding="utf-8")) or {}
        return ProjectConfig.model_validate(data)

    def save_project(self, cfg: ProjectConfig) -> Path:
        """Persist updated ProjectConfig to projects/<project_id>/project.yaml."""
        cfg.updated_at = utc_now_iso()
        pdir = self.project_dir(cfg.project_id)
        for sub in ("srs", "system-design", "figma"):
            (pdir / sub).mkdir(parents=True, exist_ok=True)
        cfg_file = self.config_path(cfg.project_id)
        payload = cfg.model_dump(mode="json")
        cfg_file.write_text(
            yaml.safe_dump(payload, allow_unicode=True, sort_keys=False),
            encoding="utf-8",
        )
        return cfg_file

    def sync_project_folder(self, project_id: str) -> ProjectConfig:
        """Non-destructively sync files found in srs/, system-design/, figma/ into project.yaml."""
        cfg = self.load_project(project_id)
        pdir = self.project_dir(project_id)

        def _scan(subdir: str) -> list[str]:
            target = pdir / subdir
            if not target.exists():
                return []
            return [
                f"{subdir}/{p.name}"
                for p in sorted(target.iterdir())
                if p.is_file() and not p.name.startswith(".") and p.name != "figma_link.md"
            ]

        cfg.srs_files = _scan("srs")
        cfg.system_design_files = _scan("system-design")
        cfg.figma.export_files = _scan("figma")

        # Also read URLs from optional figma/figma_link.md if user placed one manually
        link_md = pdir / "figma" / "figma_link.md"
        if link_md.exists():
            for line in link_md.read_text(encoding="utf-8", errors="replace").splitlines():
                candidate = line.strip()
                if "figma.com/" in candidate and candidate not in cfg.figma.urls:
                    # Extract exact URL token from line
                    m = re.search(r"https?://\S+", candidate)
                    if m and m.group(0) not in cfg.figma.urls:
                        cfg.figma.urls.append(m.group(0))

        self.save_project(cfg)
        return cfg

    def add_uploaded_file(
        self,
        project_id: str,
        category: str,
        filename: str,
        raw_bytes: bytes,
    ) -> ProjectConfig:
        """Store an uploaded file inside projects/<id>/<category>/ and update project.yaml."""
        if category not in {"srs", "system-design", "figma"}:
            raise ValueError(f"Unsupported source category '{category}'")
        pdir = self.project_dir(project_id) / category
        pdir.mkdir(parents=True, exist_ok=True)
        safe_name = Path(filename).name
        (pdir / safe_name).write_bytes(raw_bytes)
        return self.sync_project_folder(project_id)

    def inspect_and_ingest_project(
        self,
        project_id: str,
        *,
        http_get_fn: Callable[..., Any] | None = None,
    ) -> MultiSourceSnapshot:
        """Inspect and ingest all configured SRS, System Design, and Figma sources for a project."""
        cfg = self.sync_project_folder(project_id)
        pdir = self.project_dir(project_id)

        srs_blocks: list[AnchoredBlock] = []
        sys_blocks: list[AnchoredBlock] = []
        fig_blocks: list[AnchoredBlock] = []
        figma_reports: list[FigmaAccessReport] = []
        inspection_items: list[SourceInspectionItem] = []

        # 1. SRS Files
        for idx, rel in enumerate(cfg.srs_files, start=1):
            fpath = pdir / rel
            tag = f"F{idx:02d}" if len(cfg.srs_files) > 1 else None
            ext = fpath.suffix.lower()
            try:
                snap = ingest_document(
                    fpath,
                    anchor_prefix="SRS",
                    source_origin="SRS",
                    file_tag=tag,
                    allowed_extensions=SRS_EXTENSIONS,
                )
                srs_blocks.extend(snap.blocks)
                inspection_items.append(
                    SourceInspectionItem(
                        source_kind="SRS",
                        source_name=fpath.name,
                        format_or_type=ext or "unknown",
                        readable=True,
                        anchor_count=len(snap.blocks),
                        status="OK",
                    )
                )
            except Exception as exc:
                inspection_items.append(
                    SourceInspectionItem(
                        source_kind="SRS",
                        source_name=fpath.name,
                        format_or_type=ext or "unknown",
                        readable=False,
                        anchor_count=0,
                        status="UNREADABLE",
                        notes=str(exc),
                    )
                )

        # 2. System Design Files
        for idx, rel in enumerate(cfg.system_design_files, start=1):
            fpath = pdir / rel
            tag = f"F{idx:02d}" if len(cfg.system_design_files) > 1 else None
            ext = fpath.suffix.lower()
            try:
                snap = ingest_document(
                    fpath,
                    anchor_prefix="SYS",
                    source_origin="SYSTEM_DESIGN",
                    file_tag=tag,
                    allowed_extensions=SYSTEM_DESIGN_EXTENSIONS,
                )
                sys_blocks.extend(snap.blocks)
                inspection_items.append(
                    SourceInspectionItem(
                        source_kind="SYSTEM_DESIGN",
                        source_name=fpath.name,
                        format_or_type=ext or "unknown",
                        readable=True,
                        anchor_count=len(snap.blocks),
                        status="OK",
                    )
                )
            except Exception as exc:
                inspection_items.append(
                    SourceInspectionItem(
                        source_kind="SYSTEM_DESIGN",
                        source_name=fpath.name,
                        format_or_type=ext or "unknown",
                        readable=False,
                        anchor_count=0,
                        status="UNREADABLE",
                        notes=str(exc),
                    )
                )

        # 3. Figma URLs (official REST API when mode != OFFLINE_EXPORT)
        for idx, url in enumerate(cfg.figma.urls, start=1):
            if cfg.figma.access_mode == "OFFLINE_EXPORT":
                report = FigmaAccessReport(
                    url=url,
                    status="OFFLINE_ONLY",
                    message="Project đặt chế độ OFFLINE_EXPORT; bỏ qua gọi Figma REST API.",
                )
                blocks: list[AnchoredBlock] = []
            else:
                tag = f"U{idx:02d}" if len(cfg.figma.urls) > 1 else None
                report, blocks = fetch_figma_url(
                    url,
                    token_env_var=cfg.figma.token_env_var,
                    http_get_fn=http_get_fn,
                    file_tag=tag,
                )
            figma_reports.append(report)
            fig_blocks.extend(blocks)
            inspection_items.append(
                SourceInspectionItem(
                    source_kind="FIGMA",
                    source_name=url,
                    format_or_type="figma_url",
                    readable=report.status == "ACCESSIBLE",
                    anchor_count=len(blocks),
                    status=report.status,
                    notes=report.message,
                )
            )

        # 4. Figma Offline Export Files
        for idx, rel in enumerate(cfg.figma.export_files, start=1):
            fpath = pdir / rel
            tag = f"E{idx:02d}"
            ext = fpath.suffix.lower()
            try:
                blocks = ingest_figma_offline_file(fpath, file_tag=tag)
                fig_blocks.extend(blocks)
                inspection_items.append(
                    SourceInspectionItem(
                        source_kind="FIGMA",
                        source_name=fpath.name,
                        format_or_type=f"offline_{ext}",
                        readable=True,
                        anchor_count=len(blocks),
                        status="OK",
                    )
                )
            except Exception as exc:
                inspection_items.append(
                    SourceInspectionItem(
                        source_kind="FIGMA",
                        source_name=fpath.name,
                        format_or_type=f"offline_{ext}",
                        readable=False,
                        anchor_count=0,
                        status="UNREADABLE",
                        notes=str(exc),
                    )
                )

        return MultiSourceSnapshot(
            bundle_id=f"msb-{uuid.uuid4().hex[:10]}",
            project_id=project_id,
            srs_blocks=srs_blocks,
            system_design_blocks=sys_blocks,
            figma_blocks=fig_blocks,
            figma_reports=figma_reports,
            inspection_items=inspection_items,
        )
