// The controls remain keyboard-accessible Windows buttons and a standard address field.
use super::*;
use crate::canvas::Canvas;
use std::sync::OnceLock;
use windows_sys::Win32::{
    Graphics::Gdi::*,
    UI::{
        Controls::{DRAWITEMSTRUCT, ODS_FOCUS, ODS_NOFOCUSRECT, ODS_SELECTED},
        Input::KeyboardAndMouse::GetFocus,
    },
};

const PAPER: u32 = 0xfffdf8;
const INK: u32 = 0x13233a;
const TEAL: u32 = 0x0b6e77;
const MUTED: u32 = 0x486063;
const LINE: u32 = 0xd6ded8;
const WHITE: u32 = 0xffffff;

// Everything is in logical pixels at 96 DPI. welcome.png is 660 x 1060, the ratio of the art panel.
pub(super) const W: i32 = 800;
pub(super) const H: i32 = 514;
const PANEL: i32 = 320;
const COLUMN: i32 = 360;
const CARDS: i32 = 120;
const CARD: i32 = 84;
const BUTTONS: i32 = 404;
// The address box inside the open server card.
const FIELD: [i32; 4] = [60, 116, 320, 36];

// BODY is also the dialog font of source.rc, 11 pt, which the address field uses.
const HEAD: i32 = 30;
const BODY: i32 = 15;
const SMALL: i32 = 13;

pub(super) fn place(id: i32, open: bool) -> [i32; 4] {
    let server = CARDS + CARD + 12;
    match id {
        DEMO => [COLUMN, CARDS, 400, CARD],
        SERVER => [COLUMN, server, 400, if open { 2 * CARD } else { CARD }],
        ADDRESS => [
            COLUMN + FIELD[0] + 12,
            server + FIELD[1] + 7,
            FIELD[2] - 24,
            FIELD[3] - 14,
        ],
        IDCANCEL => [COLUMN, BUTTONS, 120, 48],
        _ => [COLUMN + 132, BUTTONS, 268, 48],
    }
}

// The title and subtitle a control shows, which are also its accessible name.
pub(super) fn copy(id: i32) -> (&'static str, &'static str) {
    match id {
        DEMO => (
            label("Offline demo", "Démo hors ligne"),
            label(
                "Twelve illustrated scenes, no server needed.",
                "Douze planches illustrées, sans serveur.",
            ),
        ),
        SERVER => (
            label("My Atlas", "Mon Atlas"),
            label(
                "The birds heard in your garden.",
                "Les oiseaux entendus dans votre jardin.",
            ),
        ),
        IDCANCEL => (label("Cancel", "Annuler"), ""),
        _ => (label("Apply wallpaper", "Appliquer au bureau"), ""),
    }
}

fn boxed(c: &Canvas, [x, y, w, h]: [i32; 4], r: i32, border: u32, inside: u32) {
    c.round(x, y, w, h, r, border);
    c.round(x + 1, y + 1, w - 2, h - 2, r - 1, inside);
}

unsafe fn art(dc: HDC, w: i32, h: i32) {
    static ART: OnceLock<image::RgbaImage> = OnceLock::new();
    let art = ART.get_or_init(|| {
        let mut img = image::load_from_memory(include_bytes!("../welcome.png"))
            .unwrap()
            .into_rgba8();
        for p in img.pixels_mut() {
            p.0.swap(0, 2);
        }
        img
    });
    let mut bmi: BITMAPINFO = std::mem::zeroed();
    bmi.bmiHeader.biSize = std::mem::size_of::<BITMAPINFOHEADER>() as u32;
    bmi.bmiHeader.biWidth = art.width() as i32;
    bmi.bmiHeader.biHeight = -(art.height() as i32);
    bmi.bmiHeader.biPlanes = 1;
    bmi.bmiHeader.biBitCount = 32;
    SetStretchBltMode(dc, HALFTONE);
    SetBrushOrgEx(dc, 0, 0, null_mut());
    StretchDIBits(
        dc,
        0,
        0,
        w,
        h,
        0,
        0,
        art.width() as i32,
        art.height() as i32,
        art.as_ptr() as _,
        &bmi,
        DIB_RGB_COLORS,
        SRCCOPY,
    );
}

unsafe fn show(
    dc: HDC,
    r: RECT,
    w: i32,
    h: i32,
    draw: impl FnOnce(&Canvas),
    over: impl FnOnce(HDC),
) {
    Canvas::compose(dc, w, h, r.right, r.bottom, draw, |frame| {
        over(frame);
        BitBlt(dc, 0, 0, r.right, r.bottom, frame, 0, 0, SRCCOPY);
    });
}

pub(super) unsafe fn paint(h: HWND) {
    let mut ps: PAINTSTRUCT = std::mem::zeroed();
    let dc = BeginPaint(h, &mut ps);
    let mut r: RECT = std::mem::zeroed();
    GetClientRect(h, &mut r);
    let draw = |c: &Canvas| {
        c.rect(0, 0, W, H, PAPER);
        let eyebrow = "B I R D Y G O    /    W I N D O W S";
        c.text(COLUMN, 36, SMALL, true, TEAL, eyebrow);
        let title = label("Your wallpaper", "Votre fond d’écran");
        c.heading(COLUMN, 58, HEAD, INK, title);
        let hint = [
            label(
                "Later, the bird icon next to the clock opens the settings.",
                "Ensuite, l’oiseau près de l’horloge ouvre les réglages.",
            ),
            label(
                "It is sometimes tucked into the hidden icons.",
                "Il est parfois rangé dans les icônes masquées.",
            ),
        ];
        for (line, y) in hint.into_iter().zip([464, 482]) {
            c.text(COLUMN, y, SMALL, false, MUTED, line);
        }
    };
    // The art goes straight onto the finished frame, so it is resampled once.
    show(dc, r, W, H, draw, |frame| {
        art(frame, r.right * PANEL / W, r.bottom)
    });
    EndPaint(h, &ps);
}

pub(super) unsafe fn draw(h: HWND, item: &DRAWITEMSTRUCT) {
    let id = item.CtlID as i32;
    let r = item.rcItem;
    let active = selected(h) == id;
    let pressed = item.itemState & ODS_SELECTED != 0;
    let focus = item.itemState & (ODS_FOCUS | ODS_NOFOCUSRECT) == ODS_FOCUS;
    let typing = GetFocus() == GetDlgItem(h, ADDRESS);
    let [.., w, height] = place(id, active);
    let (title, subtitle) = copy(id);
    let card = |c: &Canvas| {
        let fill = if pressed {
            0xd4e7e2
        } else if active {
            0xe8f2ed
        } else {
            WHITE
        };
        let edge = if active || focus { TEAL } else { LINE };
        let (ring, ink) = if active {
            (TEAL, TEAL)
        } else {
            (0x8ca19d, INK)
        };
        c.rect(0, 0, w, height, PAPER);
        boxed(c, [0, 0, w, height], 14, edge, fill);
        boxed(
            c,
            [20, 32, 20, 20],
            10,
            ring,
            if active { TEAL } else { WHITE },
        );
        if active {
            c.round(26, 38, 8, 8, 4, WHITE);
        }
        c.text(60, 21, BODY, true, ink, title);
        c.text(60, 45, SMALL, false, MUTED, subtitle);
        if !active || id != SERVER {
            return;
        }
        let caption = label(
            "Server address  ·  HTTP or HTTPS",
            "Adresse du serveur  ·  HTTP ou HTTPS",
        );
        c.text(FIELD[0], 90, SMALL, true, MUTED, caption);
        // The address field sits on top of this box; see select() in source.rs.
        boxed(c, FIELD, 8, if typing { TEAL } else { LINE }, WHITE);
    };
    let button = |c: &Canvas| {
        c.rect(0, 0, w, height, PAPER);
        if id == IDOK {
            let fill = if pressed { 0x064d49 } else { TEAL };
            c.round(0, 0, w, height, height / 2, fill);
        }
        let ink = if id == IDOK { WHITE } else { MUTED };
        c.centered(14, w, BODY, ink, title);
    };
    if id == DEMO || id == SERVER {
        show(item.hDC, r, w, height, card, |_| ());
    } else {
        show(item.hDC, r, w, height, button, |_| ());
    }
    if focus {
        let inset = -8 * r.right / w;
        let mut ring = r;
        InflateRect(&mut ring, inset, inset);
        DrawFocusRect(item.hDC, &ring);
    }
}

#[test]
fn art_fills_its_panel() {
    let art = image::load_from_memory(include_bytes!("../welcome.png")).unwrap();
    assert_eq!(
        (PANEL as f32 * art.height() as f32 / art.width() as f32).round() as i32,
        H
    );
}
