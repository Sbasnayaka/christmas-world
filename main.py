import json
import math
import random
import traceback
from pyscript import document, window
from pyscript.ffi import create_proxy, is_none

# --- Edit your greeting here ---
TITLE_TEXT = "Merry Christmas, My Best Friend"
STORAGE_KEY = "py_math_xmas_wishes_v3"

TWO_PI = 2.0 * math.pi
GOLDEN_ANGLE = math.pi * (3.0 - math.sqrt(5.0))

_proxies = []


def keep_proxy(fn):
    p = create_proxy(fn)
    _proxies.append(p)
    return p


def remove_boot_msg():
    try:
        el = document.getElementById("boot-msg")
        if not is_none(el):
            el.remove()
    except Exception:
        pass


def show_error(msg):
    remove_boot_msg()
    try:
        el = document.getElementById("py-fatal-err")
        if is_none(el):
            el = document.createElement("pre")
            el.id = "py-fatal-err"
            el.style.position = "fixed"
            el.style.left = "12px"
            el.style.top = "12px"
            el.style.right = "12px"
            el.style.zIndex = "999"
            el.style.padding = "12px"
            el.style.color = "#ffd2d2"
            el.style.background = "rgba(90,10,20,0.92)"
            el.style.whiteSpace = "pre-wrap"
            el.style.fontFamily = "monospace"
            el.style.fontSize = "13px"
            document.body.appendChild(el)
        el.textContent = "Python error:\n" + str(msg)
    except Exception:
        pass


def rand(a, b):
    return a + (b - a) * random.random()


def main():
    # --- Create full-screen canvas directly from Python ---
    document.body.style.margin = "0"
    document.body.style.padding = "0"
    document.body.style.overflow = "hidden"
    document.body.style.background = "#020510"
    document.body.style.userSelect = "none"

    canvas = document.createElement("canvas")
    canvas.style.position = "fixed"
    canvas.style.left = "0"
    canvas.style.top = "0"
    canvas.style.width = "100vw"
    canvas.style.height = "100vh"
    canvas.style.display = "block"
    canvas.style.cursor = "pointer"
    canvas.style.touchAction = "none"
    document.body.appendChild(canvas)

    ctx = canvas.getContext("2d")
    view = {"W": 1000.0, "H": 700.0}

    def resize(_evt=None):
        dpr = float(window.devicePixelRatio or 1.0)
        if dpr > 1.5:
            dpr = 1.5
        view["W"] = float(window.innerWidth or 800.0)
        view["H"] = float(window.innerHeight or 600.0)
        canvas.width = int(view["W"] * dpr)
        canvas.height = int(view["H"] * dpr)
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0)

    def make_glow_sprite(r, g, b, size=24):
        c = document.createElement("canvas")
        c.width = size
        c.height = size
        sctx = c.getContext("2d")
        half = size * 0.5
        grad = sctx.createRadialGradient(half, half, 0.0, half, half, half)
        grad.addColorStop(0.0, "rgba(255,255,255,1.0)")
        grad.addColorStop(0.22, f"rgba({r},{g},{b},0.95)")
        grad.addColorStop(0.55, f"rgba({r},{g},{b},0.32)")
        grad.addColorStop(1.0, f"rgba({r},{g},{b},0.0)")
        sctx.fillStyle = grad
        sctx.fillRect(0, 0, size, size)
        return c

    sprites = [
        make_glow_sprite(255, 255, 255),  # 0: snow white
        make_glow_sprite(42, 224, 130),   # 1: emerald green
        make_glow_sprite(255, 214, 92),   # 2: star gold
        make_glow_sprite(255, 78, 108),   # 3: ruby red
        make_glow_sprite(110, 210, 255),  # 4: icy cyan
        make_glow_sprite(255, 148, 48),   # 5: carrot amber
        make_glow_sprite(139, 98, 62),    # 6: warm wood
        make_glow_sprite(178, 132, 255),  # 7: aurora violet
    ]

    px, py, pz = [], [], []
    vx, vy, vz = [], [], []
    tx, ty, tz = [], [], []
    gx, gy, gz = [], [], []
    sp, sz, ph = [], [], []

    def add_particle(wx, wy, wz, sprite_idx, size):
        ang = rand(0.0, TWO_PI)
        rad = 2.6 + rand(0.0, 4.2)
        gx.append(math.cos(ang) * rad)
        gy.append(rand(-2.4, 2.4))
        gz.append(math.sin(ang) * rad)

        px.append(gx[-1])
        py.append(gy[-1])
        pz.append(gz[-1])
        vx.append(0.0)
        vy.append(0.0)
        vz.append(0.0)
        tx.append(wx)
        ty.append(wy)
        tz.append(wz)
        sp.append(sprite_idx)
        sz.append(size)
        ph.append(rand(0.0, TWO_PI))

    # --- Build 3D Christmas World math targets (2,617 particles) ---
    tree_x, tree_base, tree_h = -0.15, -1.30, 3.05

    # Tree trunk (70)
    for _ in range(70):
        a = rand(0.0, TWO_PI)
        r = 0.16 * math.sqrt(rand(0.4, 1.0))
        add_particle(
            tree_x + math.cos(a) * r,
            tree_base - 0.18 + rand(0.0, 0.42),
            math.sin(a) * r,
            6,
            rand(0.045, 0.068),
        )

    # Golden-angle conical pine tree + ornaments (960)
    for i in range(960):
        u = i / 960.0
        ang = i * GOLDEN_ANGLE * 5.0
        tier_wave = 1.0 + 0.16 * math.sin(u * math.pi * 11.0)
        r = (0.04 + (u ** 0.92) * 1.18) * tier_wave * (0.72 + 0.28 * random.random())
        y = tree_base + tree_h * (1.0 - u) + 0.12
        wx = tree_x + math.cos(ang) * r
        wz = math.sin(ang) * r
        if i % 9 == 0:
            add_particle(wx, y, wz, (2, 3, 4, 5, 0)[i % 5], rand(0.075, 0.11))
        else:
            add_particle(wx, y, wz, 1, rand(0.045, 0.078))

    # Golden spiral garland (170)
    for i in range(170):
        u = i / 170.0
        ang = u * TWO_PI * 5.5
        r = (0.07 + u * 1.16) * (1.0 + 0.06 * math.sin(u * math.pi * 11.0))
        y = tree_base + tree_h * (1.0 - u) + 0.12
        add_particle(tree_x + math.cos(ang) * r, y, math.sin(ang) * r, 2, rand(0.055, 0.082))

    # 5-point polar star topper (85)
    star_y = tree_base + tree_h + 0.26
    for i in range(85):
        edge = i % 10
        frac = random.random()
        a0 = math.pi * 0.5 + edge * (math.pi / 5.0)
        a1 = math.pi * 0.5 + (edge + 1) * (math.pi / 5.0)
        r0 = 0.34 if edge % 2 == 0 else 0.14
        r1 = 0.14 if edge % 2 == 0 else 0.34
        sx = tree_x + (math.cos(a0) * r0) * (1.0 - frac) + (math.cos(a1) * r1) * frac
        sy = star_y + (math.sin(a0) * r0) * (1.0 - frac) + (math.sin(a1) * r1) * frac
        add_particle(sx, sy, rand(-0.05, 0.05), 2, rand(0.065, 0.105))

    # Snowman via 3D Fibonacci spheres
    sm_x, sm_z = 1.55, 0.28
    for cy, sr, cnt in (
        (tree_base + 0.44, 0.52, 165),
        (tree_base + 1.12, 0.37, 130),
        (tree_base + 1.64, 0.26, 100),
    ):
        for i in range(cnt):
            yy = 1.0 - (2.0 * (i + 0.5)) / float(cnt)
            rr = math.sqrt(max(0.0, 1.0 - yy * yy))
            theta = i * GOLDEN_ANGLE
            add_particle(
                sm_x + math.cos(theta) * rr * sr,
                cy + yy * sr,
                sm_z + math.sin(theta) * rr * sr,
                0,
                rand(0.048, 0.072),
            )

    head_y, torso_y = tree_base + 1.64, tree_base + 1.12
    for by in (torso_y + 0.13, torso_y, torso_y - 0.13):
        add_particle(sm_x, by, sm_z - 0.38, 3, 0.075)
    add_particle(sm_x - 0.09, head_y + 0.06, sm_z - 0.25, 4, 0.062)
    add_particle(sm_x + 0.09, head_y + 0.06, sm_z - 0.25, 4, 0.062)

    # Carrot nose cone
    for k in range(18):
        u = k / 18.0
        nr = (1.0 - u) * 0.055
        na = k * GOLDEN_ANGLE
        add_particle(
            sm_x + math.cos(na) * nr,
            head_y + math.sin(na) * nr,
            sm_z - 0.24 - u * 0.28,
            5,
            0.055,
        )

    # Scarf ring + waving tail
    neck_y = tree_base + 1.40
    for i in range(44):
        a = (i / 44.0) * TWO_PI
        add_particle(sm_x + math.cos(a) * 0.29, neck_y, sm_z + math.sin(a) * 0.29, 3, 0.065)
    for i in range(20):
        u = i / 20.0
        add_particle(
            sm_x + 0.24 + u * 0.36,
            neck_y - u * 0.22 + math.sin(u * 4.5) * 0.04,
            sm_z - 0.12,
            3,
            0.062,
        )

    # Top hat
    hat_y = head_y + 0.22
    for i in range(36):
        a = (i / 36.0) * TWO_PI
        add_particle(sm_x + math.cos(a) * 0.30, hat_y, sm_z + math.sin(a) * 0.30, 4, 0.052)
    for i in range(24):
        a = (i / 24.0) * TWO_PI
        add_particle(sm_x + math.cos(a) * 0.20, hat_y + 0.05, sm_z + math.sin(a) * 0.20, 3, 0.055)
    for i in range(42):
        a = (i / 42.0) * TWO_PI * 2.0
        add_particle(
            sm_x + math.cos(a) * 0.19,
            hat_y + 0.08 + (i / 42.0) * 0.34,
            sm_z + math.sin(a) * 0.19,
            4,
            0.048,
        )

    # Magical Wishing Board golden arched portal
    wb_x, wb_y, wb_z = -1.95, tree_base + 0.95, 0.15
    wb_w, wb_h = 0.62, 0.50
    for i in range(110):
        per = (i / 110.0) * 4.0
        if per < 1.0:
            fx, fy = -wb_w + per * (2.0 * wb_w), -wb_h
        elif per < 2.0:
            fx, fy = wb_w, -wb_h + (per - 1.0) * (2.0 * wb_h)
        elif per < 3.0:
            fx, fy = wb_w - (per - 2.0) * (2.0 * wb_w), wb_h + math.sin((per - 2.0) * math.pi) * 0.20
        else:
            fx, fy = -wb_w, wb_h - (per - 3.0) * (2.0 * wb_h)
        add_particle(wb_x + fx, wb_y + fy, wb_z, 2, rand(0.058, 0.09))
    for i in range(28):
        fy = tree_base + (i / 28.0) * (wb_y - wb_h - tree_base)
        add_particle(wb_x + rand(-0.04, 0.04), fy, wb_z, 6, 0.052)

    # Shimmering sinusoidal snow hills (420)
    for _ in range(420):
        gx_w = rand(-3.5, 3.5)
        gz_w = rand(-2.3, 2.5)
        gy_w = tree_base - 0.12 + 0.18 * math.sin(gx_w * 0.9) + 0.12 * math.cos(gz_w * 1.1)
        add_particle(gx_w, gy_w, gz_w, 4 if random.random() < 0.32 else 0, rand(0.038, 0.068))

    # Aurora Borealis ribbons overhead (190)
    for i in range(190):
        u = i / 190.0
        band = i % 2
        ax = -4.2 + u * 8.4
        ay = 2.05 + band * 0.32 + math.sin(u * 6.5) * 0.25 + rand(-0.08, 0.08)
        az = 1.6 + math.cos(u * 4.5 + band) * 0.55
        add_particle(ax, ay, az, 1 if band == 0 else 7, rand(0.065, 0.105))

    num_p = len(px)

    # --- Floating Snow & 6-Fold Hexagonal Snowflakes ---
    snow_x = [random.random() for _ in range(120)]
    snow_y = [random.random() for _ in range(120)]
    snow_z = [rand(0.35, 1.0) for _ in range(120)]
    snow_ph = [rand(0.0, TWO_PI) for _ in range(120)]
    snow_ang = [rand(0.0, TWO_PI) for _ in range(120)]
    snow_spin = [rand(-0.9, 0.9) for _ in range(120)]
    snow_crystal = [random.random() < 0.32 for _ in range(120)]

    # --- State ---
    st = {
        "mode": "vortex",
        "cam_yaw": 0.0,
        "cam_pitch": 0.08,
        "target_yaw": 0.0,
        "target_pitch": 0.08,
        "auto_spin": 0.0,
        "last_ts": 0.0,
        "elapsed": 0.0,
    }
    wish_meteors = []
    wish_stars = []
    sparks = []
    toast = {"text": "", "timer": 0.0}
    board_rect = {"x0": 0.0, "y0": 0.0, "x1": 0.0, "y1": 0.0}
    btn_rect = {"x0": 0.0, "y0": 0.0, "x1": 0.0, "y1": 0.0}

    def load_wishes():
        try:
            raw = window.localStorage.getItem(STORAGE_KEY)
            if not is_none(raw) and raw:
                return json.loads(str(raw))
        except Exception:
            pass
        return []

    def save_wishes(items):
        try:
            window.localStorage.setItem(STORAGE_KEY, json.dumps(items))
        except Exception:
            pass

    wishes = load_wishes()
    for idx, text in enumerate(wishes):
        fx = 0.16 + ((idx * 0.6180339887) % 0.68)
        fy = 0.13 + (((idx * 0.3819660113) + 0.05) % 0.22)
        wish_stars.append({"fx": fx, "fy": fy, "text": text, "ph": idx * 1.3})

    def explode_particles(strength=6.5):
        for i in range(num_p):
            a = rand(0.0, TWO_PI)
            b = rand(-1.0, 1.0)
            r = math.sqrt(max(0.0, 1.0 - b * b))
            spd = strength * rand(0.35, 1.15)
            vx[i] += math.cos(a) * r * spd
            vy[i] += b * spd
            vz[i] += math.sin(a) * r * spd

    def ripple_at(mx, my):
        for _ in range(36):
            ang = rand(0.0, TWO_PI)
            spd = rand(45.0, 210.0)
            sparks.append({
                "x": mx,
                "y": my,
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd - 20.0,
                "life": 1.0,
                "decay": rand(0.8, 1.6),
                "r": rand(6.0, 14.0),
                "sp": 2 if random.random() < 0.7 else 0,
            })

    def prompt_wish():
        recent = "\n".join("- " + w for w in wishes[-4:]) if wishes else "(no wishes yet)"
        try:
            ans = window.prompt(
                f"Magical Wishing Board ({len(wishes)} wishes)\n{recent}\n\nWrite a new Christmas wish:"
            )
        except Exception:
            ans = None
        if is_none(ans) or ans is None:
            return
        text = str(ans).strip()
        if not text:
            return
        text = text[:100]
        wishes.append(text)
        save_wishes(wishes)
        W, H = view["W"], view["H"]
        p0x = (board_rect["x0"] + board_rect["x1"]) * 0.5
        p0y = (board_rect["y0"] + board_rect["y1"]) * 0.5
        if p0x <= 0.0:
            p0x, p0y = W * 0.25, H * 0.58
        p2x, p2y = rand(W * 0.14, W * 0.86), rand(H * 0.12, H * 0.32)
        p1x = (p0x + p2x) * 0.5 + rand(-W * 0.14, W * 0.14)
        p1y = min(p0y, p2y) - H * 0.18
        wish_meteors.append({
            "t": 0.0,
            "p0": (p0x, p0y),
            "p1": (p1x, p1y),
            "p2": (p2x, p2y),
            "text": text,
        })
        toast["text"] = "Wish sent to the stars!"
        toast["timer"] = 2.4

    def on_pointer_move(evt):
        if st["mode"] != "world":
            return
        W, H = view["W"], view["H"]
        st["target_yaw"] = ((float(evt.clientX) / W) - 0.5) * 0.75
        st["target_pitch"] = 0.08 + ((float(evt.clientY) / H) - 0.5) * 0.35

    def on_click(evt):
        mx = float(evt.clientX)
        my = float(evt.clientY)
        W, H = view["W"], view["H"]

        if st["mode"] == "vortex":
            st["mode"] = "world"
            explode_particles(6.5)
            ripple_at(mx, my)
            return

        if (btn_rect["x0"] <= mx <= btn_rect["x1"] and btn_rect["y0"] <= my <= btn_rect["y1"]) or (
            board_rect["x0"] <= mx <= board_rect["x1"] and board_rect["y0"] <= my <= board_rect["y1"]
        ):
            prompt_wish()
            return

        for ws in wish_stars:
            dx = mx - ws["fx"] * W
            dy = my - ws["fy"] * H
            if dx * dx + dy * dy < 484.0:
                toast["text"] = ws["text"]
                toast["timer"] = 3.5
                ripple_at(ws["fx"] * W, ws["fy"] * H)
                return

        ripple_at(mx, my)
        explode_particles(2.2)

    def on_keydown(evt):
        k = str(evt.key).lower()
        if k == "w" and st["mode"] == "world":
            prompt_wish()
        elif k == " " and st["mode"] == "world":
            explode_particles(5.2)

    def draw_crystal_flake(x, y, radius, angle):
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(angle)
        ctx.strokeStyle = "rgba(235, 248, 255, 0.85)"
        ctx.lineWidth = max(0.9, radius * 0.12)
        ctx.beginPath()
        for arm in range(6):
            ang = arm * (TWO_PI / 6.0)
            ca, sa = math.cos(ang), math.sin(ang)
            ctx.moveTo(0.0, 0.0)
            ctx.lineTo(ca * radius, sa * radius)
            bx, by = ca * radius * 0.60, sa * radius * 0.60
            bl = radius * 0.34
            for off in (-0.85, 0.85):
                ctx.moveTo(bx, by)
                ctx.lineTo(bx + math.cos(ang + off) * bl, by + math.sin(ang + off) * bl)
        ctx.stroke()
        ctx.restore()

    def draw_panel_box(x, y, w, h, fill, stroke):
        ctx.fillStyle = fill
        ctx.fillRect(x, y, w, h)
        ctx.strokeStyle = stroke
        ctx.lineWidth = 1.2
        ctx.strokeRect(x, y, w, h)

    def frame(ts=0.0):
        try:
            W, H = view["W"], view["H"]
            t = float(ts) * 0.001
            dt = (t - st["last_ts"]) if st["last_ts"] > 0.0 else 0.016
            if dt > 0.05:
                dt = 0.05
            st["last_ts"] = t
            st["elapsed"] += dt
            elapsed = st["elapsed"]

            ctx.globalCompositeOperation = "source-over"
            bg = ctx.createLinearGradient(0.0, 0.0, 0.0, H)
            bg.addColorStop(0.0, "#020614")
            bg.addColorStop(0.6, "#061229")
            bg.addColorStop(1.0, "#0a1c38")
            ctx.fillStyle = bg
            ctx.fillRect(0.0, 0.0, W, H)

            if st["mode"] == "vortex":
                st["auto_spin"] += dt * 0.36
                st["cam_yaw"] = st["auto_spin"]
                st["cam_pitch"] = 0.18 * math.sin(elapsed * 0.45)
            else:
                st["auto_spin"] += dt * 0.18
                desired_yaw = st["target_yaw"] + math.sin(st["auto_spin"]) * 0.18
                st["cam_yaw"] += (desired_yaw - st["cam_yaw"]) * min(1.0, dt * 3.0)
                st["cam_pitch"] += (st["target_pitch"] - st["cam_pitch"]) * min(1.0, dt * 3.0)

            cy, sy = math.cos(st["cam_yaw"]), math.sin(st["cam_yaw"])
            cp, sp_ang = math.cos(st["cam_pitch"]), math.sin(st["cam_pitch"])
            if W >= H:
                cam_dist = 6.2
                focal = min(W, H) * 0.92
            else:
                cam_dist = 7.4
                focal = W * 1.15
            cx_scr = W * 0.50
            cy_scr = H * 0.56

            stiff = 1.6 if st["mode"] == "vortex" else 22.0
            damp = 0.90 if st["mode"] == "vortex" else 0.86
            damp_step = damp ** (dt * 60.0)

            ctx.globalCompositeOperation = "lighter"

            # Project wishing board hit box
            wb_cx, wb_cy, wb_cz = -1.95, -0.35, 0.15
            wx0 = wb_cx * cy - wb_cz * sy
            wz0 = wb_cx * sy + wb_cz * cy
            wy0 = wb_cy * cp - wz0 * sp_ang
            wz1 = wb_cy * sp_ang + wz0 * cp + cam_dist
            if wz1 > 0.5:
                wb_sc = focal / wz1
                bsx = cx_scr + wx0 * wb_sc
                bsy = cy_scr - wy0 * wb_sc
                board_rect["x0"], board_rect["x1"] = bsx - 0.72 * wb_sc, bsx + 0.72 * wb_sc
                board_rect["y0"], board_rect["y1"] = bsy - 0.65 * wb_sc, bsy + 0.65 * wb_sc

            is_vortex = st["mode"] == "vortex"
            for i in range(num_p):
                if is_vortex:
                    tgt_x = gx[i]
                    tgt_y = gy[i] + math.sin(elapsed * 0.8 + ph[i]) * 0.25
                    tgt_z = gz[i]
                else:
                    tgt_x, tgt_y, tgt_z = tx[i], ty[i], tz[i]

                vx[i] = (vx[i] + (tgt_x - px[i]) * stiff * dt) * damp_step
                vy[i] = (vy[i] + (tgt_y - py[i]) * stiff * dt) * damp_step
                vz[i] = (vz[i] + (tgt_z - pz[i]) * stiff * dt) * damp_step
                px[i] += vx[i] * dt
                py[i] += vy[i] * dt
                pz[i] += vz[i] * dt

                rx = px[i] * cy - pz[i] * sy
                rz = px[i] * sy + pz[i] * cy
                ry = py[i] * cp - rz * sp_ang
                rz2 = py[i] * sp_ang + rz * cp + cam_dist
                if rz2 < 0.6:
                    continue
                inv = focal / rz2
                sx = cx_scr + rx * inv
                sy_p = cy_scr - ry * inv
                if sx < -40.0 or sx > W + 40.0 or sy_p < -40.0 or sy_p > H + 40.0:
                    continue

                twinkle = 0.78 + 0.28 * math.sin(elapsed * 3.1 + ph[i])
                r_px = sz[i] * inv * twinkle
                if r_px < 1.8:
                    r_px = 1.8
                elif r_px > 26.0:
                    r_px = 26.0
                ctx.drawImage(sprites[sp[i]], sx - r_px, sy_p - r_px, r_px * 2.0, r_px * 2.0)

            for ws in wish_stars:
                wx_s, wy_s = ws["fx"] * W, ws["fy"] * H
                pulse = 14.0 + 5.0 * math.sin(elapsed * 2.6 + ws["ph"])
                ctx.drawImage(sprites[2], wx_s - pulse, wy_s - pulse, pulse * 2.0, pulse * 2.0)

            for m in wish_meteors[:]:
                m["t"] += dt * 0.68
                u = min(1.0, m["t"])
                inv_u = 1.0 - u
                p0x, p0y = m["p0"]
                p1x, p1y = m["p1"]
                p2x, p2y = m["p2"]
                mx_p = inv_u * inv_u * p0x + 2.0 * inv_u * u * p1x + u * u * p2x
                my_p = inv_u * inv_u * p0y + 2.0 * inv_u * u * p1y + u * u * p2y
                for k in range(1, 7):
                    tu = max(0.0, u - k * 0.025)
                    ti = 1.0 - tu
                    tx_m = ti * ti * p0x + 2.0 * ti * tu * p1x + tu * tu * p2x
                    ty_m = ti * ti * p0y + 2.0 * ti * tu * p1y + tu * tu * p2y
                    rr = 13.0 - k * 1.4
                    ctx.drawImage(sprites[2], tx_m - rr, ty_m - rr, rr * 2.0, rr * 2.0)
                ctx.drawImage(sprites[0], mx_p - 15.0, my_p - 15.0, 30.0, 30.0)
                if m["t"] >= 1.0:
                    ripple_at(p2x, p2y)
                    wish_stars.append({"fx": p2x / W, "fy": p2y / H, "text": m["text"], "ph": rand(0.0, TWO_PI)})
                    wish_meteors.remove(m)

            for s in sparks[:]:
                s["life"] -= s["decay"] * dt
                if s["life"] <= 0.0:
                    sparks.remove(s)
                    continue
                s["vy"] += 160.0 * dt
                s["x"] += s["vx"] * dt
                s["y"] += s["vy"] * dt
                rr = s["r"] * s["life"]
                ctx.drawImage(sprites[s["sp"]], s["x"] - rr, s["y"] - rr, rr * 2.0, rr * 2.0)

            ctx.globalCompositeOperation = "source-over"
            for i in range(len(snow_x)):
                snow_y[i] += (0.045 + 0.085 * snow_z[i]) * dt
                snow_x[i] += (math.sin(elapsed * 0.8 + snow_ph[i]) * 0.018 + 0.008 * snow_z[i]) * dt
                snow_ang[i] += snow_spin[i] * dt
                if snow_y[i] > 1.04:
                    snow_y[i] = -0.04
                    snow_x[i] = random.random()
                if snow_x[i] > 1.04:
                    snow_x[i] = -0.04
                elif snow_x[i] < -0.04:
                    snow_x[i] = 1.04
                fx_p, fy_p = snow_x[i] * W, snow_y[i] * H
                if snow_crystal[i]:
                    draw_crystal_flake(fx_p, fy_p, 4.0 + 4.5 * snow_z[i], snow_ang[i])
                else:
                    ctx.fillStyle = "rgba(240, 248, 255, 0.72)"
                    ctx.beginPath()
                    ctx.arc(fx_p, fy_p, 1.3 + 2.1 * snow_z[i], 0.0, TWO_PI)
                    ctx.fill()

            ctx.textAlign = "center"
            if is_vortex:
                pulse_a = 0.72 + 0.28 * math.sin(elapsed * 2.4)
                ctx.font = f"700 {max(20, min(42, int(W * 0.052)))}px system-ui, sans-serif"
                ctx.fillStyle = "#fff6d6"
                ctx.fillText(TITLE_TEXT, W * 0.5, H * 0.44)
                ctx.font = f"500 {max(14, min(20, int(W * 0.025)))}px system-ui, sans-serif"
                ctx.fillStyle = f"rgba(195, 228, 255, {pulse_a:.2f})"
                ctx.fillText("✦ Click anywhere to awaken the Christmas particle world ✦", W * 0.5, H * 0.52)
            else:
                ctx.font = f"700 {max(18, min(30, int(W * 0.036)))}px system-ui, sans-serif"
                ctx.fillStyle = "#fff6d6"
                ctx.fillText(TITLE_TEXT, W * 0.5, 42.0)

                if board_rect["x1"] > board_rect["x0"]:
                    ctx.font = "600 12px system-ui, sans-serif"
                    ctx.fillStyle = "#ffe596"
                    ctx.fillText("Wishing Board", (board_rect["x0"] + board_rect["x1"]) * 0.5, board_rect["y0"] - 8.0)

                bw, bh = 230.0, 38.0
                bx, by = (W - bw) * 0.5, H - 56.0
                btn_rect["x0"], btn_rect["y0"] = bx, by
                btn_rect["x1"], btn_rect["y1"] = bx + bw, by + bh
                draw_panel_box(bx, by, bw, bh, "rgba(10, 24, 52, 0.72)", "rgba(255, 224, 130, 0.65)")
                ctx.font = "600 14px system-ui, sans-serif"
                ctx.fillStyle = "#fff4c2"
                ctx.fillText(f"✦ Make a Wish ({len(wishes)})", W * 0.5, by + 24.0)

                if toast["timer"] > 0.0:
                    toast["timer"] -= dt
                    tw = min(W * 0.86, max(220.0, ctx.measureText(toast["text"]).width + 44.0))
                    tx_b, ty_b = (W - tw) * 0.5, 62.0
                    draw_panel_box(tx_b, ty_b, tw, 34.0, "rgba(10, 24, 52, 0.88)", "rgba(255, 224, 130, 0.8)")
                    ctx.fillStyle = "#fff6d6"
                    ctx.fillText("✦ " + toast["text"], W * 0.5, ty_b + 22.0)

            window.requestAnimationFrame(frame_proxy)
        except BaseException:
            show_error(traceback.format_exc())

    resize()
    remove_boot_msg()
    window.addEventListener("resize", keep_proxy(resize))
    window.addEventListener("pointermove", keep_proxy(on_pointer_move))
    canvas.addEventListener("click", keep_proxy(on_click))
    window.addEventListener("keydown", keep_proxy(on_keydown))
    frame_proxy = keep_proxy(frame)
    window.requestAnimationFrame(frame_proxy)


try:
    main()
except BaseException:
    show_error(traceback.format_exc())
