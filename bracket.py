"""
Parametric 3D CAD model for Musashi LAL-315 Sensor Light Beam Clamp Bracket (v2).

Design requirements:
- Wooden beam cross-section: 130 mm (H) x 102 mm (W)
- Non-slip rubber sheet: 1.0 mm thickness on all 4 sides
- 2-piece bolted clamp (upper + lower U-brackets) with 4x M6 bolts & captive M6 nuts
- Vertical cylindrical neck (~100 mm drop below clamp) + smooth 90-deg elbow & gusset
  leading horizontally forward (+Y) into the rear of the upright attachment block
- Integrated LAL-315 rear attachment block (76.4 x 37.4 x 16.0 mm, 66.4 mm flat width,
  0.3 mm/side FDM fit clearance) rotated 90 deg about its long axis (X) so the sensor
  light mounts UPRIGHT (lamps on top +Z, sensor on bottom -Z, facing horizontally +Y)
  while keeping the 76.4 mm long edge parallel to the 102 mm beam width
- 4x M6 mounting holes (top, bottom, left, right) centered 10.0 mm from the outer rim
  (rear face of block) with drop-in captive JIS/ISO M6 hex nut pockets open on the
  front tip face (+Y)
- Fits flat on Creality K1 build plate (220 x 220 x 250 mm) with continuous layer strength
  and upward-facing support-free M6 nut pockets
"""

from __future__ import annotations

import math
from pathlib import Path
from build123d import (
    Axis,
    Box,
    BuildLine,
    BuildPart,
    BuildSketch,
    Circle,
    Compound,
    Cylinder,
    GeomType,
    Line,
    Locations,
    Mesher,
    Mode,
    Plane,
    Polygon,
    RegularPolygon,
    Rot,
    ThreePointArc,
    Unit,
    chamfer,
    export_step,
    export_stl,
    extrude,
    fillet,
    loft,
    make_face,
    revolve,
)

# =============================================================================
# Parametric Dimensions (all units in mm)
# =============================================================================

# Beam & rubber sheet
BEAM_W = 102.0  # X width of wooden beam
BEAM_H = 130.0  # Z height of wooden beam
RUBBER_T = 1.0  # Non-slip rubber sheet thickness per side
CLAMP_GAP = 4.0  # Vertical gap between upper & lower flanges at nominal stack

# Derived inner cavity dimensions
INNER_W = BEAM_W + 2.0 * RUBBER_T  # 104.0 mm
INNER_H_NOMINAL = BEAM_H + 2.0 * RUBBER_T  # 132.0 mm
HALF_CAVITY_H = (INNER_H_NOMINAL - CLAMP_GAP) / 2.0  # 64.0 mm per half

# Clamp frame geometry
CLAMP_WALL = 10.0  # Structural wall thickness of U-clamp
CLAMP_DEPTH = 48.0  # Extrusion depth along beam (Y axis: -24..+24)
FLANGE_W = 22.0  # Width of each side clamping flange beyond outer wall
FLANGE_T = 12.0  # Vertical thickness of each clamping flange
INNER_CORNER_R = 1.0  # Inner corner fillet matching 1.0 mm rubber bend radius
OUTER_CORNER_R = 6.0  # Outer corner fillet of U-frame

# M6 fastener geometry (JIS/ISO M6: shaft 6.0, nut AF 10.0, nut thickness 5.0)
M6_BORE_D = 6.6  # M6 clearance hole diameter
M6_NUT_AF = 10.4  # Hex pocket across-flats (10.0 + 0.4 clearance)
M6_NUT_THK = 5.5  # Hex pocket slot width (5.0 + 0.5 clearance)
M6_FLANGE_NUT_DEPTH = 5.2  # Captive nut counterbore depth on upper flange top face
CLAMP_BOLT_Y_PITCH = 24.0  # 2 bolts per flange at y = +-12.0 mm

# Vertical hanging neck + 90-deg forward elbow
NECK_DROP = 105.0  # Vertical drop from clamp bottom (-76) to elbow/block center (-181)
NECK_D = 32.0  # Cylindrical neck & elbow diameter (< 37.4 mm block height)
NECK_FLARE_D = 44.0  # Reinforced conical flare diameter at clamp root (< 48 mm depth)
NECK_FLARE_H = 15.0  # Height of conical root reinforcement
ELBOW_FWD_LEN = 30.0  # Distance from vertical neck axis (Y=0) to block rear rim (Y=+30)
# Gives 14 mm horizontal clearance in front of Ø32 vertical neck
ELBOW_GUSSET_THK = 12.0  # Thickness (X) of inside 90-deg elbow gusset rib

# Musashi LAL-315 attachment block (original: 77 x 38 x 16, flat width 67)
BLOCK_CLEARANCE = 0.3  # Per-side FDM fit clearance
BLOCK_W = (
    77.0 - 2.0 * BLOCK_CLEARANCE
)  # 76.4 mm (along X, parallel to 102 mm beam width)
BLOCK_FLAT_W = 67.0 - 2.0 * BLOCK_CLEARANCE  # 66.4 mm (flat top/bottom width along X)
BLOCK_H = 38.0 - 2.0 * BLOCK_CLEARANCE  # 37.4 mm (along Z, upright)
BLOCK_D = 16.0  # 16.0 mm (along +Y, horizontal insertion)
BLOCK_TIP_CHAMFER = 0.6  # Lead-in chamfer on front tip face (+Y)

# 4x M6 mounting holes on attachment block (top +Z, bottom -Z, left -X, right +X)
LIGHT_HOLE_FROM_RIM = 10.0  # Center distance from rear rim (Y_BLOCK_BACK)
BLOCK_WALL_TB = 3.5  # Outer plastic wall thickness for top/bottom nut pockets (Z)
BLOCK_WALL_LR = 3.8  # Outer plastic wall thickness for left/right nut pockets (X)
BLOCK_BORE_DEPTH_TB = 14.5  # Total bore depth from +-Z face (fits M6x12..M6x15)
BLOCK_BORE_DEPTH_LR = 16.5  # Total bore depth from +-X face (fits M6x12..M6x16)

# Key Z coordinates in assembly space (beam center = Z 0)
Z_UPPER_MATING = CLAMP_GAP / 2.0  # +2.0
Z_UPPER_INNER_TOP = Z_UPPER_MATING + HALF_CAVITY_H  # +66.0
Z_UPPER_OUTER_TOP = Z_UPPER_INNER_TOP + CLAMP_WALL  # +76.0

Z_LOWER_MATING = -CLAMP_GAP / 2.0  # -2.0
Z_LOWER_INNER_BOT = Z_LOWER_MATING - HALF_CAVITY_H  # -66.0
Z_LOWER_OUTER_BOT = Z_LOWER_INNER_BOT - CLAMP_WALL  # -76.0
Z_BLOCK_CENTER = Z_LOWER_OUTER_BOT - NECK_DROP  # -181.0
Z_BLOCK_TOP = Z_BLOCK_CENTER + BLOCK_H / 2.0  # -162.3
Z_BLOCK_BOT = Z_BLOCK_CENTER - BLOCK_H / 2.0  # -199.7

# Key Y coordinates for upright horizontal attachment block
Y_BLOCK_BACK = ELBOW_FWD_LEN  # +30.0 (rear open rim of light)
Y_BLOCK_TIP = Y_BLOCK_BACK + BLOCK_D  # +46.0 (front tip seated on backplate)
Y_LIGHT_HOLE = (
    Y_BLOCK_BACK + LIGHT_HOLE_FROM_RIM
)  # +40.0 (10 mm from rim, 6 mm from tip)

# Derived X coordinates
X_INNER = INNER_W / 2.0  # 52.0
X_OUTER = X_INNER + CLAMP_WALL  # 62.0
X_FLANGE_END = X_OUTER + FLANGE_W  # 84.0 (total width 168.0 mm)
X_BOLT = X_OUTER + FLANGE_W / 2.0  # 73.0 (11 mm from U-wall and flange edge)


def _u_clamp_profile_points(is_upper: bool) -> list[tuple[float, float]]:
    """Return closed 2D XZ polygon points for the U-clamp half with side flanges."""
    if is_upper:
        z_mate = Z_UPPER_MATING
        z_flange = z_mate + FLANGE_T
        z_in = Z_UPPER_INNER_TOP
        z_out = Z_UPPER_OUTER_TOP
        return [
            (-X_FLANGE_END, z_mate),
            (-X_INNER, z_mate),
            (-X_INNER, z_in),
            (X_INNER, z_in),
            (X_INNER, z_mate),
            (X_FLANGE_END, z_mate),
            (X_FLANGE_END, z_flange),
            (X_OUTER, z_flange),
            (X_OUTER, z_out),
            (-X_OUTER, z_out),
            (-X_OUTER, z_flange),
            (-X_FLANGE_END, z_flange),
        ]
    else:
        z_mate = Z_LOWER_MATING
        z_flange = z_mate - FLANGE_T
        z_in = Z_LOWER_INNER_BOT
        z_out = Z_LOWER_OUTER_BOT
        return [
            (-X_FLANGE_END, z_mate),
            (-X_FLANGE_END, z_flange),
            (-X_OUTER, z_flange),
            (-X_OUTER, z_out),
            (X_OUTER, z_out),
            (X_OUTER, z_flange),
            (X_FLANGE_END, z_flange),
            (X_FLANGE_END, z_mate),
            (X_INNER, z_mate),
            (X_INNER, z_in),
            (-X_INNER, z_in),
            (-X_INNER, z_mate),
        ]


def _build_u_half_base(is_upper: bool):
    """Build extruded U-clamp half with fillets and M6 flange bolt holes."""
    pts = _u_clamp_profile_points(is_upper)
    z_mate = Z_UPPER_MATING if is_upper else Z_LOWER_MATING
    z_flange = (z_mate + FLANGE_T) if is_upper else (z_mate - FLANGE_T)
    z_in = Z_UPPER_INNER_TOP if is_upper else Z_LOWER_INNER_BOT
    z_out = Z_UPPER_OUTER_TOP if is_upper else Z_LOWER_OUTER_BOT

    with BuildPart() as bp:
        with BuildSketch(Plane.XZ):
            Polygon(*pts, align=None)
        extrude(amount=CLAMP_DEPTH / 2.0, both=True)

        y_edges = bp.edges().filter_by(Axis.Y)
        outer_corner_edges = [
            e
            for e in y_edges
            if abs(abs(e.center().X) - X_OUTER) < 0.2
            and abs(e.center().Z - z_out) < 0.2
        ]
        if outer_corner_edges:
            fillet(outer_corner_edges, radius=OUTER_CORNER_R)

        y_edges = bp.edges().filter_by(Axis.Y)
        inner_corner_edges = [
            e
            for e in y_edges
            if abs(abs(e.center().X) - X_INNER) < 0.2 and abs(e.center().Z - z_in) < 0.2
        ]
        if inner_corner_edges:
            fillet(inner_corner_edges, radius=INNER_CORNER_R)

        y_edges = bp.edges().filter_by(Axis.Y)
        flange_root_edges = [
            e
            for e in y_edges
            if abs(abs(e.center().X) - X_OUTER) < 0.2
            and abs(e.center().Z - z_flange) < 0.2
        ]
        if flange_root_edges:
            fillet(flange_root_edges, radius=4.0)

        z_edges = bp.edges().filter_by(Axis.Z)
        flange_tip_edges = [
            e for e in z_edges if abs(abs(e.center().X) - X_FLANGE_END) < 0.2
        ]
        if flange_tip_edges:
            fillet(flange_tip_edges, radius=4.0)

        bolt_locs = [
            (sx * X_BOLT, sy * CLAMP_BOLT_Y_PITCH / 2.0, (z_mate + z_flange) / 2.0)
            for sx in (-1.0, 1.0)
            for sy in (-1.0, 1.0)
        ]
        with Locations(*bolt_locs):
            Cylinder(
                radius=M6_BORE_D / 2.0,
                height=FLANGE_T + 4.0,
                mode=Mode.SUBTRACT,
            )

        if is_upper:
            nut_r = (M6_NUT_AF / 2.0) / math.cos(math.radians(30.0))
            with BuildSketch(Plane.XY.offset(z_flange)):
                with Locations(
                    *[
                        (sx * X_BOLT, sy * CLAMP_BOLT_Y_PITCH / 2.0)
                        for sx in (-1.0, 1.0)
                        for sy in (-1.0, 1.0)
                    ]
                ):
                    RegularPolygon(radius=nut_r, side_count=6, rotation=0)
            extrude(amount=-M6_FLANGE_NUT_DEPTH, mode=Mode.SUBTRACT)

    return bp.part


def build_upper_clamp():
    """Build the upper U-clamp half."""
    return _build_u_half_base(is_upper=True)


def _nut_dropin_y_coords() -> tuple[float, float, float, float]:
    """
    Compute exact drop-in M6 hex nut pocket coordinates along Y (open at Y_BLOCK_TIP).

    When a steel JIS/ISO M6 hex nut (AF=10.0 mm, circumradius=5.7735 mm) is pushed
    backward (-Y) into the 60-degree V-cradle, its threaded axis seats at exact
    Y_LIGHT_HOLE (+40.0 mm) and its front corner stays recessed 0.23 mm inside
    Y_BLOCK_TIP (+46.0 mm).
    """
    steel_nut_r = (10.0 / 2.0) / math.cos(math.radians(30.0))  # 5.7735 mm
    y_apex = Y_LIGHT_HOLE - steel_nut_r  # 34.2265 mm
    half_af = M6_NUT_AF / 2.0  # 5.20 mm
    y_shoulder = y_apex + half_af * math.tan(math.radians(30.0))  # 37.2287 mm
    y_open = Y_BLOCK_TIP + 1.0  # extend 1 mm past tip
    return half_af, y_apex, y_shoulder, y_open


def build_lower_clamp():
    """Build lower U-clamp + 105 mm vertical neck + analytic 90-deg torus elbow + upright LAL-315 block."""
    u_base = _build_u_half_base(is_upper=False)

    # Analytic 90-deg bent pipe elbow: vertical cylinder + 90-deg revolved torus + horizontal cylinder
    r_bend = 20.0
    z_bend_start = Z_BLOCK_CENTER + r_bend  # -161.0

    # 1. Vertical cylindrical neck from clamp bottom (-75, 1 mm embedded) down to elbow start (-161)
    vert_len = (Z_LOWER_OUTER_BOT + 1.0) - z_bend_start  # 86.0 mm
    with BuildPart() as vert_bp:
        with Locations((0.0, 0.0, z_bend_start + vert_len / 2.0)):
            Cylinder(radius=NECK_D / 2.0, height=vert_len)
    vert_part = vert_bp.part

    # 2. Analytic 90-deg torus bend centered at (0, +r_bend, z_bend_start), axis along +X:
    #    Revolves Circle(R=16) at (0, 0, -161) by +90 deg -> lands cleanly at (0, +20, -181)
    with BuildPart() as bend_bp:
        with BuildSketch(Plane.XY.offset(z_bend_start)):
            Circle(radius=NECK_D / 2.0)
        revolve(
            axis=Axis((0.0, r_bend, z_bend_start), (1.0, 0.0, 0.0)),
            revolution_arc=90.0,
        )
    bend_part = bend_bp.part

    # 3. Horizontal cylindrical boss from elbow end (Y=+20) to block rear (+31, 1 mm embedded)
    horiz_len = (Y_BLOCK_BACK + 1.0) - r_bend  # 11.0 mm
    with BuildPart() as horiz_bp:
        with Locations((0.0, r_bend + horiz_len / 2.0, Z_BLOCK_CENTER)):
            Cylinder(
                radius=NECK_D / 2.0,
                height=horiz_len,
                rotation=(90.0, 0.0, 0.0),
            )
    horiz_part = horiz_bp.part

    # 4. Reinforced conical gusset collar at the clamp-to-neck root (-76 to -91)
    with BuildPart() as flare_bp:
        with BuildSketch(Plane.XY.offset(Z_LOWER_OUTER_BOT)):
            Circle(radius=NECK_FLARE_D / 2.0)
        with BuildSketch(Plane.XY.offset(Z_LOWER_OUTER_BOT - NECK_FLARE_H)):
            Circle(radius=NECK_D / 2.0)
        loft()
        with Locations((0.0, 0.0, Z_LOWER_OUTER_BOT + 0.5)):
            Cylinder(radius=NECK_FLARE_D / 2.0, height=1.0)
    flare_part = flare_bp.part

    # 5. Inside 90-degree elbow gusset rib (stays 4 mm behind light rear rim Y=+30)
    rib_y_back = 4.0
    rib_y_front = Y_BLOCK_BACK - 4.0  # +26.0 (4 mm clear of light rim)
    rib_z_bot = Z_BLOCK_CENTER  # -181.0 (embedded into boss)
    rib_z_top = Z_BLOCK_CENTER + NECK_D / 2.0 + 30.0  # -135.0 (30 mm tall brace)
    rib_z_front = (
        Z_BLOCK_CENTER + NECK_D / 2.0 - 2.0
    )  # -167.0 (embedded into top of boss)
    with BuildPart() as rib_bp:
        with BuildSketch(Plane.YZ):
            Polygon(
                (rib_y_back, rib_z_bot),
                (rib_y_front, rib_z_bot),
                (rib_y_front, rib_z_front),
                (NECK_D / 2.0 - 2.0, rib_z_top),
                (rib_y_back, rib_z_top),
                align=None,
            )
        extrude(amount=ELBOW_GUSSET_THK / 2.0, both=True)
    rib_part = rib_bp.part

    # 6. Upright Musashi LAL-315 attachment block (Y = +30..+46)
    hw_flat = BLOCK_FLAT_W / 2.0  # 33.2 mm
    hw_max = BLOCK_W / 2.0  # 38.2 mm
    hh = BLOCK_H / 2.0  # 18.7 mm
    zc = Z_BLOCK_CENTER  # -181.0 mm

    with BuildPart() as block_bp:
        with BuildSketch(Plane.XZ.offset(-Y_BLOCK_BACK)):
            with BuildLine():
                Line((-hw_flat, zc + hh), (hw_flat, zc + hh))
                ThreePointArc((hw_flat, zc + hh), (hw_max, zc), (hw_flat, zc - hh))
                Line((hw_flat, zc - hh), (-hw_flat, zc - hh))
                ThreePointArc((-hw_flat, zc - hh), (-hw_max, zc), (-hw_flat, zc + hh))
            make_face()
        extrude(amount=-BLOCK_D)
    block_part = block_bp.part

    # Fuse all additive solids cleanly using explicit OCCT boolean union
    part = (
        u_base + vert_part + bend_part + horiz_part + flare_part + rib_part + block_part
    )

    # 7. Smooth stress-relief fillets on neck junctions and front tip lead-in chamfer
    root_circle_edges = [
        e
        for e in part.edges()
        if e.geom_type == GeomType.CIRCLE
        and abs(e.center().Z - Z_LOWER_OUTER_BOT) < 0.2
        and abs(e.radius - NECK_FLARE_D / 2.0) < 0.5
    ]
    if root_circle_edges:
        part = fillet(root_circle_edges, radius=2.5)

    flare_end_edges = [
        e
        for e in part.edges()
        if e.geom_type == GeomType.CIRCLE
        and abs(e.center().Z - (Z_LOWER_OUTER_BOT - NECK_FLARE_H)) < 0.2
        and abs(e.radius - NECK_D / 2.0) < 0.5
    ]
    if flare_end_edges:
        part = fillet(flare_end_edges, radius=5.0)

    boss_block_edges = [
        e
        for e in part.edges()
        if e.geom_type == GeomType.CIRCLE
        and abs(e.center().Y - Y_BLOCK_BACK) < 0.2
        and abs(e.radius - NECK_D / 2.0) < 0.5
    ]
    if boss_block_edges:
        part = fillet(boss_block_edges, radius=2.0)

    tip_edges = [e for e in part.edges() if abs(e.center().Y - Y_BLOCK_TIP) < 0.2]
    if tip_edges:
        part = chamfer(tip_edges, length=BLOCK_TIP_CHAMFER)

    # 8. Build all 4x M6 mounting bores + 4x drop-in captive M6 hex nut pocket cutters
    half_af, y_apex, y_shoulder, y_open = _nut_dropin_y_coords()
    tb_pts = [
        (-half_af, y_open),
        (-half_af, y_shoulder),
        (0.0, y_apex),
        (half_af, y_shoulder),
        (half_af, y_open),
    ]
    lr_pts = [
        (y_open, zc - half_af),
        (y_shoulder, zc - half_af),
        (y_apex, zc),
        (y_shoulder, zc + half_af),
        (y_open, zc + half_af),
    ]

    with BuildPart() as cutters_bp:
        # Top (+Z) & Bottom (-Z) M6 bores
        for sz in (1.0, -1.0):
            z_bore = zc + sz * (hh - BLOCK_BORE_DEPTH_TB / 2.0 + 0.5)
            with Locations((0.0, Y_LIGHT_HOLE, z_bore)):
                Cylinder(radius=M6_BORE_D / 2.0, height=BLOCK_BORE_DEPTH_TB + 1.0)
        # Left (-X) & Right (+X) M6 bores
        for sx in (1.0, -1.0):
            x_bore = sx * (hw_max - BLOCK_BORE_DEPTH_LR / 2.0 + 0.5)
            with Locations((x_bore, Y_LIGHT_HOLE, zc)):
                Cylinder(
                    radius=M6_BORE_D / 2.0,
                    height=BLOCK_BORE_DEPTH_LR + 1.0,
                    rotation=(0.0, 90.0, 0.0),
                )
        # Top (+Z) & Bottom (-Z) drop-in nut pockets
        for sz in (1.0, -1.0):
            z_outer = zc + sz * (hh - BLOCK_WALL_TB)
            z_mid = z_outer - sz * (M6_NUT_THK / 2.0)
            with BuildSketch(Plane.XY.offset(z_mid)):
                Polygon(*tb_pts, align=None)
            extrude(amount=M6_NUT_THK / 2.0, both=True)
        # Left (-X) & Right (+X) drop-in nut pockets
        for sx in (1.0, -1.0):
            x_outer = sx * (hw_max - BLOCK_WALL_LR)
            x_mid = x_outer - sx * (M6_NUT_THK / 2.0)
            with BuildSketch(Plane.YZ.offset(x_mid)):
                Polygon(*lr_pts, align=None)
            extrude(amount=M6_NUT_THK / 2.0, both=True)

    part = part - cutters_bp.part
    return part


def orient_for_print(part):
    """
    Rotate assembly part so its rear face (Y = -24 mm) lies flat on the Creality K1
    build plate (Z_print = 0) and model +Y points straight UP (+Z_print):
    - Clamp frame lies flat on the bed with continuous layers along the U-arms & 105 mm neck.
    - The 90-deg forward boss and upright attachment block grow straight UP (+Z_print).
    - All 4 drop-in M6 hex nut pockets open straight UPWARD on the top print face (100% support-free!).
    """
    # Rotate +90 deg about X: (X, Y, Z) -> (X, -Z, Y)
    rotated = part.moved(Rot(90, 0, 0))
    bb = rotated.bounding_box()
    cx = (bb.min.X + bb.max.X) / 2.0
    cy = (bb.min.Y + bb.max.Y) / 2.0
    return rotated.translate((-cx, -cy, -bb.min.Z))


def main():
    out_dir = Path(__file__).resolve().parent / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("Building upper clamp...")
    upper = build_upper_clamp()
    print(
        "Building lower clamp (105 mm neck + 90-deg elbow + upright LAL-315 block)..."
    )
    lower = build_lower_clamp()

    for name, p in [("Upper Clamp", upper), ("Lower Clamp", lower)]:
        bb = p.bounding_box()
        valid = p.is_valid() if callable(p.is_valid) else bool(p.is_valid)
        print(
            f"[{name}] valid={valid} | "
            f"bbox_mm=({bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f}) | "
            f"vol={p.volume / 1000.0:.2f} cm^3"
        )
        assert valid, f"{name} failed BRep validity check!"

    def _safe_vol(shape) -> float:
        if shape is None:
            return 0.0
        solids = shape.solids() if hasattr(shape, "solids") else []
        if not solids:
            return 0.0
        return float(shape.volume)

    # 1. Upper-Lower clamp interference check
    inter_vol = _safe_vol(upper & lower)
    print(f"[Assembly] Upper-Lower interference volume = {inter_vol:.6f} mm^3")
    assert inter_vol < 1e-6, f"Upper and lower clamps interfere: {inter_vol} mm^3!"

    # 2. Wooden beam (102 x 130 sharp) & wrapped rubber stack (104 x 132, R=1) clearance
    with BuildPart() as wood_bp:
        Box(BEAM_W, CLAMP_DEPTH + 40.0, BEAM_H)
    wood_beam = wood_bp.part
    with BuildPart() as rubber_bp:
        Box(INNER_W, CLAMP_DEPTH + 40.0, INNER_H_NOMINAL)
        fillet(rubber_bp.edges().filter_by(Axis.Y), radius=RUBBER_T)
    beam_stack = rubber_bp.part
    for name, p in [("Upper", upper), ("Lower", lower)]:
        w_vol = _safe_vol(p & wood_beam)
        b_vol = _safe_vol(p & beam_stack)
        print(
            f"[Beam+Rubber Fit] {name} overlap: wood(102x130)={w_vol:.6f} mm^3, "
            f"rubber_stack(104x132,R1)={b_vol:.6f} mm^3"
        )
        assert w_vol < 1e-6, f"{name} collides with 102x130 wooden beam!"
        assert b_vol < 1e-6, f"{name} collides with 104x132 rubber stack!"

    # 3. Virtual steel JIS M6 hex nut drop-in clearance check on all 4 upright block pockets
    steel_nut_r = (10.0 / 2.0) / math.cos(math.radians(30.0))
    steel_nut_thk = 5.0
    zc = Z_BLOCK_CENTER

    # Top/Bottom nuts live in XY planes (rotation=30 -> apex along +-Y)
    for label, z_pos in [
        ("Top", zc + BLOCK_H / 2.0 - BLOCK_WALL_TB - M6_NUT_THK / 2.0),
        ("Bottom", zc - BLOCK_H / 2.0 + BLOCK_WALL_TB + M6_NUT_THK / 2.0),
    ]:
        with BuildPart() as nut_bp:
            with BuildSketch(Plane.XY.offset(z_pos)):
                with Locations((0.0, Y_LIGHT_HOLE)):
                    RegularPolygon(radius=steel_nut_r, side_count=6, rotation=30)
            extrude(amount=steel_nut_thk / 2.0, both=True)
        n_vol = _safe_vol(lower & nut_bp.part)
        print(f"[M6 Nut Fit - {label}] overlap with lower clamp = {n_vol:.6f} mm^3")
        assert n_vol < 1e-3, f"Steel M6 nut collides in {label} pocket: {n_vol} mm^3!"

    # Left/Right nuts live in YZ planes (local X = Y, local Y = Z; rotation=0 -> apex along +-local X = +-Y)
    for label, x_pos in [
        ("Right", +(BLOCK_W / 2.0 - BLOCK_WALL_LR - M6_NUT_THK / 2.0)),
        ("Left", -(BLOCK_W / 2.0 - BLOCK_WALL_LR - M6_NUT_THK / 2.0)),
    ]:
        with BuildPart() as nut_bp:
            with BuildSketch(Plane.YZ.offset(x_pos)):
                with Locations((Y_LIGHT_HOLE, zc)):
                    RegularPolygon(radius=steel_nut_r, side_count=6, rotation=0)
            extrude(amount=steel_nut_thk / 2.0, both=True)
        n_vol = _safe_vol(lower & nut_bp.part)
        print(f"[M6 Nut Fit - {label}] overlap with lower clamp = {n_vol:.6f} mm^3")
        assert n_vol < 1e-3, f"Steel M6 nut collides in {label} pocket: {n_vol} mm^3!"

    # 4. Orient print-ready parts & verify Creality K1 (220 x 220 x 250 mm) fit
    upper_print = orient_for_print(upper)
    lower_print = orient_for_print(lower)
    for name, p in [("Upper (print)", upper_print), ("Lower (print)", lower_print)]:
        bb = p.bounding_box()
        print(
            f"[K1 Bed Check - {name}] "
            f"X={bb.size.X:.2f} (<=220), Y={bb.size.Y:.2f} (<=220), Z={bb.size.Z:.2f} (<=250)"
        )
        assert (
            bb.size.X <= 220.0 and bb.size.Y <= 220.0 and bb.size.Z <= 250.0
        ), f"{name} exceeds Creality K1 build volume!"

    # 5. Export STEP, STL, and native mm-scaled 3MF
    export_step(upper, str(out_dir / "sensorlight_bracket_upper.step"))
    export_step(lower, str(out_dir / "sensorlight_bracket_lower.step"))
    assembly = Compound(children=[upper, lower])
    export_step(assembly, str(out_dir / "sensorlight_bracket_assembly.step"))

    export_stl(
        upper_print,
        str(out_dir / "sensorlight_bracket_upper_print.stl"),
        tolerance=0.05,
        angular_tolerance=0.1,
    )
    export_stl(
        lower_print,
        str(out_dir / "sensorlight_bracket_lower_print.stl"),
        tolerance=0.05,
        angular_tolerance=0.1,
    )
    export_stl(
        upper,
        str(out_dir / "sensorlight_bracket_upper_asm.stl"),
        tolerance=0.05,
        angular_tolerance=0.1,
    )
    export_stl(
        lower,
        str(out_dir / "sensorlight_bracket_lower_asm.stl"),
        tolerance=0.05,
        angular_tolerance=0.1,
    )

    for stem, part in [
        ("sensorlight_bracket_upper_print", upper_print),
        ("sensorlight_bracket_lower_print", lower_print),
    ]:
        mesher = Mesher(unit=Unit.MM)
        mesher.add_shape(part, part_number=stem)
        mesher.write(str(out_dir / f"{stem}.3mf"))

    import trimesh

    for stem in ("sensorlight_bracket_upper_print", "sensorlight_bracket_lower_print"):
        mesh = trimesh.load(str(out_dir / f"{stem}.stl"))
        assert mesh.is_watertight, f"{stem}.stl is NOT watertight!"
        assert mesh.is_volume, f"{stem}.stl is NOT a valid closed volume!"
        print(
            f"[STL Mesh - {stem}] watertight={mesh.is_watertight}, "
            f"faces={len(mesh.faces)}, vol={mesh.volume / 1000.0:.2f} cm^3"
        )

    print("\nAll STEP, STL, and 3MF exports completed and verified!")


if __name__ == "__main__":
    main()
