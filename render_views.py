"""
Generate multi-view 3D shaded renders and exact 2D engineering cross-sections
directly from the real OpenCASCADE-exported STL meshes for visual sign-off (v2 upright mount).
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def _plot_mesh_3d(ax, mesh: trimesh.Trimesh, base_rgb: tuple[float, float, float], alpha: float = 1.0):
    """Plot a shaded triangulated mesh with directional lighting."""
    tris = mesh.triangles
    normals = mesh.face_normals
    light_dir = np.array([0.45, -0.55, 0.70])
    light_dir = light_dir / np.linalg.norm(light_dir)
    shade = np.clip(0.35 + 0.65 * np.abs(normals @ light_dir), 0.25, 1.0)
    colors = np.zeros((len(tris), 4))
    colors[:, 0] = base_rgb[0] * shade
    colors[:, 1] = base_rgb[1] * shade
    colors[:, 2] = base_rgb[2] * shade
    colors[:, 3] = alpha

    poly = Poly3DCollection(tris, facecolors=colors, edgecolors="none", linewidths=0.0)
    ax.add_collection3d(poly)


def _set_equal_3d(ax, meshes: list[trimesh.Trimesh], pad: float = 10.0):
    pts = np.vstack([m.bounds for m in meshes])
    lo = pts.min(axis=0)
    hi = pts.max(axis=0)
    center = (lo + hi) / 2.0
    span = max(hi - lo) / 2.0 + pad
    ax.set_xlim(center[0] - span, center[0] + span)
    ax.set_ylim(center[1] - span, center[1] + span)
    ax.set_zlim(center[2] - span, center[2] + span)
    ax.set_box_aspect([1, 1, 1])


def render_assembly_views(out_dir: Path):
    upper = trimesh.load(str(out_dir / "sensorlight_bracket_upper_asm.stl"))
    lower = trimesh.load(str(out_dir / "sensorlight_bracket_lower_asm.stl"))
    beam = trimesh.creation.box(extents=[102.0, 140.0, 130.0])

    fig = plt.figure(figsize=(14, 11), dpi=160)
    fig.patch.set_facecolor("#f8f9fb")

    views = [
        ("Front-Right Iso (Upright Light Mount Facing +Y)", 18, 42, True),
        ("Close Front-Iso (Block Tip & 4x Drop-In M6 Nut Pockets)", 12, 65, False),
        ("Side View (YZ Plane — 90-deg Elbow & Upright Block)", 0, 0, True),
        ("Front View (XZ Plane — 76.4 mm Block Parallel to 102 mm Beam)", 0, 90, True),
    ]

    for idx, (title, elev, azim, show_beam) in enumerate(views, start=1):
        ax = fig.add_subplot(2, 2, idx, projection="3d")
        ax.set_facecolor("#f8f9fb")
        if show_beam:
            _plot_mesh_3d(ax, beam, (0.78, 0.62, 0.42), alpha=0.22)
        _plot_mesh_3d(ax, upper, (0.28, 0.50, 0.72), alpha=1.0)
        _plot_mesh_3d(ax, lower, (0.22, 0.34, 0.48), alpha=1.0)
        _set_equal_3d(ax, [upper, lower], pad=10.0)
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, fontsize=10.5, fontweight="bold", pad=6)
        ax.set_xlabel("X (mm)", fontsize=8)
        ax.set_ylabel("Y (mm)", fontsize=8)
        ax.set_zlabel("Z (mm)", fontsize=8)
        ax.tick_params(labelsize=7)

    plt.tight_layout()
    out_path = out_dir / "render_assembly_4view.png"
    plt.savefig(out_path, dpi=160)
    plt.close(fig)
    print(f"Saved {out_path}")


def _draw_section(ax, mesh: trimesh.Trimesh, plane_origin, plane_normal, x_idx: int, y_idx: int, color: str, label: str):
    sec = mesh.section(plane_origin=plane_origin, plane_normal=plane_normal)
    if sec is None:
        return
    first = True
    for entity in sec.entities:
        pts = sec.vertices[entity.points]
        ax.plot(
            pts[:, x_idx],
            pts[:, y_idx],
            color=color,
            linewidth=1.8,
            label=label if first else None,
        )
        first = False


def render_cross_sections(out_dir: Path):
    upper = trimesh.load(str(out_dir / "sensorlight_bracket_upper_asm.stl"))
    lower = trimesh.load(str(out_dir / "sensorlight_bracket_lower_asm.stl"))

    fig, axes = plt.subplots(2, 2, figsize=(15, 13), dpi=160)
    fig.patch.set_facecolor("white")

    # 1. Full Side YZ Section at X = 0.05 mm (Beam + Clamp + 105mm Neck + 90-deg Elbow + Gusset + Top/Bottom M6 Nuts!)
    ax = axes[0, 0]
    _draw_section(ax, upper, [0.05, 0, 0], [1, 0, 0], 1, 2, "#2b6cb0", "Upper Clamp")
    _draw_section(ax, lower, [0.05, 0, 0], [1, 0, 0], 1, 2, "#1a365d", "Lower Clamp (Elbow + Block)")
    # Wooden beam & approximate LAL-315 light body outline (facing +Y upright!)
    ax.plot([-60, 120, 120, -60, -60], [-65, -65, 65, 65, -65], "--", color="#b7791f", linewidth=1.4, label="Wooden Beam (H=130)")
    # Approximate LAL-315 envelope: silver housing Y=30..105, Z=-201..-160; lamp heads Y=45..125, Z=-160..-80
    ax.plot([30, 105, 105, 30, 30], [-202, -202, -160, -160, -202], "-.", color="#718096", linewidth=1.2, label="LAL-315 Housing (ref)")
    ax.plot([45, 120, 120, 45, 45], [-160, -160, -85, -85, -160], ":", color="#dd6b20", linewidth=1.4, label="LED Lamp Heads (ref ~75mm)")
    ax.set_xlim(-50, 135)
    ax.set_ylim(-215, 85)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.35)
    ax.set_title("Section YZ (X=0): Side Profile — Upright Light Facing +Y", fontweight="bold")
    ax.set_xlabel("Y — Along Beam / Light Front Direction (mm)")
    ax.set_ylabel("Z — Vertical (mm)")
    ax.legend(fontsize=8, loc="upper right", framealpha=0.92)

    # 2. XZ Section at Y = +12 mm (Flange M6 Bolts, Captive Nuts & 4mm Clamp Gap)
    ax = axes[0, 1]
    _draw_section(ax, upper, [0, 12.0, 0], [0, 1, 0], 0, 2, "#2b6cb0", "Upper Clamp")
    _draw_section(ax, lower, [0, 12.0, 0], [0, 1, 0], 0, 2, "#1a365d", "Lower Clamp")
    ax.plot([-51, 51, 51, -51, -51], [-65, -65, 65, 65, -65], "--", color="#b7791f", linewidth=1.2, label="Wooden Beam (102x130)")
    ax.plot([-52, 52, 52, -52, -52], [-66, -66, 66, 66, -66], ":", color="#e53e3e", linewidth=1.1, label="Rubber 1mm (104x132)")
    ax.set_xlim(-95, 95)
    ax.set_ylim(-90, 90)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.35)
    ax.set_title("Section XZ (Y=+12 mm): Flange M6 Bolts, Captive Nuts & 4mm Gap", fontweight="bold")
    ax.set_xlabel("X (mm)")
    ax.set_ylabel("Z (mm)")
    ax.legend(fontsize=8, loc="center", framealpha=0.92)

    # 3. Close-up YZ Section at X = 0.05 mm (Elbow, Gusset & Top/Bottom M6 Bores & Nut Slots)
    ax = axes[1, 0]
    _draw_section(ax, lower, [0.05, 0, 0], [1, 0, 0], 1, 2, "#1a365d", "Lower Clamp (X=0)")
    ax.axvline(40.0, color="#e53e3e", linestyle="--", linewidth=1.1, label="M6 Hole Center (Y=+40, 10mm from rim)")
    ax.axvline(30.0, color="#38a169", linestyle=":", linewidth=1.1, label="Block Rim (Y=+30)")
    ax.axvline(46.0, color="#718096", linestyle=":", linewidth=1.1, label="Block Tip (Y=+46)")
    ax.set_xlim(-22, 54)
    ax.set_ylim(-206, -134)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.35)
    ax.set_title("Close-Up Section YZ (X=0): 90-deg Elbow, Gusset & Top/Bottom M6 Nuts", fontweight="bold")
    ax.set_xlabel("Y (mm)")
    ax.set_ylabel("Z (mm)")
    ax.legend(fontsize=8, loc="upper left")

    # 4. Close-up XZ Section at Y = +40 mm (Upright Attachment Block through all 4 M6 holes & nuts)
    ax = axes[1, 1]
    _draw_section(ax, lower, [0, 40.0, 0], [0, 1, 0], 0, 2, "#1a365d", "Block Cross-Section (Y=+40)")
    _draw_section(ax, lower, [0, 45.2, 0], [0, 1, 0], 0, 2, "#dd6b20", "Near Front Tip (Y=+45.2)")
    ax.set_xlim(-45, 45)
    ax.set_ylim(-207, -155)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.35)
    ax.set_title("Close-Up Section XZ (Y=+40 mm): Upright Block 4x M6 Bores & Nut Pockets", fontweight="bold")
    ax.set_xlabel("X — Parallel to 102 mm Beam Width (mm)")
    ax.set_ylabel("Z — Upright Height (mm)")
    ax.legend(fontsize=8, loc="lower right")

    plt.tight_layout()
    out_path = out_dir / "render_cross_sections.png"
    plt.savefig(out_path, dpi=160)
    plt.close(fig)
    print(f"Saved {out_path}")


def render_print_plate_layout(out_dir: Path):
    upper_p = trimesh.load(str(out_dir / "sensorlight_bracket_upper_print.stl"))
    lower_p = trimesh.load(str(out_dir / "sensorlight_bracket_lower_print.stl"))

    fig = plt.figure(figsize=(13, 6.2), dpi=160)
    fig.patch.set_facecolor("#f8f9fb")

    for idx, (title, mesh, color) in enumerate(
        [
            ("Plate 1: Lower Clamp + Elbow + Upright Block (168 x 198 x 70 mm)", lower_p, (0.22, 0.34, 0.48)),
            ("Plate 2: Upper Clamp (168 x 74 x 48 mm)", upper_p, (0.28, 0.50, 0.72)),
        ],
        start=1,
    ):
        ax = fig.add_subplot(1, 2, idx, projection="3d")
        ax.set_facecolor("#f8f9fb")
        bx = [-110, 110, 110, -110, -110]
        by = [-110, -110, 110, 110, -110]
        bz = [0, 0, 0, 0, 0]
        ax.plot(bx, by, bz, color="#e53e3e", linewidth=2.0, label="Creality K1 Bed (220x220 mm)")
        _plot_mesh_3d(ax, mesh, color, alpha=1.0)
        ax.set_xlim(-120, 120)
        ax.set_ylim(-120, 120)
        ax.set_zlim(0, 120)
        ax.set_box_aspect([240, 240, 120])
        ax.view_init(elev=32, azim=-50)
        ax.set_title(title, fontsize=10.0, fontweight="bold")
        ax.set_xlabel("Bed X (mm)", fontsize=8)
        ax.set_ylabel("Bed Y (mm)", fontsize=8)
        ax.set_zlabel("Print Z (mm)", fontsize=8)
        ax.legend(fontsize=8, loc="upper right")

    plt.tight_layout()
    out_path = out_dir / "render_k1_print_plates.png"
    plt.savefig(out_path, dpi=160)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "output"
    render_assembly_views(out)
    render_cross_sections(out)
    render_print_plate_layout(out)
