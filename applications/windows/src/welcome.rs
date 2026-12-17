// The controls remain keyboard-accessible Windows buttons and a standard address field.
use super::*;
use std::sync::OnceLock;
use windows_sys::Win32::{
    Graphics::Gdi::*,
    UI::Controls::{DRAWITEMSTRUCT, ODS_FOCUS, ODS_NOFOCUSRECT, ODS_SELECTED},
};

const PAPER: u32 = 0xfffdf8;
const INK: u32 = 0x13233a;
const TEAL: u32 = 0x0b6e77;
const MUTED: u32 = 0x486063;
const LINE: u32 = 0xd6ded8;

fn color(c: u32) -> u32 {
    c.swap_bytes() >> 8
}

unsafe fn rect(h: HWND, x: i32, y: i32, w: i32, height: i32) -> RECT {
    let mut r = RECT {
        left: x,
        top: y,
        right: x + w,
        bottom: y + height,
    };
    MapDialogRect(h, &mut r);
    r
}

unsafe fn text(
    h: HWND,
    dc: HDC,
    mut bounds: RECT,
    size: i32,
    weight: i32,
    ink: u32,
    s: &str,
    centered: bool,
) {
    let face = if size > 13 { "Georgia" } else { "Segoe UI" };
    let font = CreateFontW(
        -rect(h, 0, 0, 0, size).bottom,
        0,
        0,
        0,
        weight,
        0,
        0,
        0,
        1,
        0,
        0,
        CLEARTYPE_QUALITY as _,
        0,
        wide(face).as_ptr(),
    );
    let old = SelectObject(dc, font);
    SetBkMode(dc, TRANSPARENT as _);
    SetTextColor(dc, color(ink));
    let flags = DT_SINGLELINE
        | DT_VCENTER
        | DT_NOPREFIX
        | DT_END_ELLIPSIS
        | if centered { DT_CENTER } else { DT_LEFT };
    DrawTextW(dc, wide(s).as_ptr(), -1, &mut bounds, flags);
    SelectObject(dc, old);
    DeleteObject(font);
}

unsafe fn rounded(dc: HDC, r: RECT, d: i32, border: u32, inside: u32) {
    let old = SelectObject(dc, GetStockObject(DC_PEN));
    let brush = SelectObject(dc, GetStockObject(DC_BRUSH));
    SetDCPenColor(dc, color(border));
    SetDCBrushColor(dc, color(inside));
    RoundRect(dc, r.left, r.top, r.right, r.bottom, d, d);
    SelectObject(dc, brush);
    SelectObject(dc, old);
}

pub(super) unsafe fn paint(h: HWND) {
    let mut ps: PAINTSTRUCT = std::mem::zeroed();
    let dc = BeginPaint(h, &mut ps);
    let mut bounds: RECT = std::mem::zeroed();
    GetClientRect(h, &mut bounds);
    SetDCBrushColor(dc, color(PAPER));
    FillRect(dc, &bounds, GetStockObject(DC_BRUSH));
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
        rect(h, 0, 0, 180, 0).right,
        bounds.bottom,
        0,
        0,
        art.width() as i32,
        art.height() as i32,
        art.as_ptr() as _,
        &bmi,
        DIB_RGB_COLORS,
        SRCCOPY,
    );
    let line = |y, height, size, weight, ink, s| {
        text(
            h,
            dc,
            rect(h, 203, y, 230, height),
            size,
            weight,
            ink,
            s,
            false,
        )
    };
    line(
        20,
        12,
        7,
        700,
        TEAL,
        label(
            "B I R D Y G O    /    W I N D O W S",
            "B I R D Y G O    /    W I N D O W S",
        ),
    );
    line(
        33,
        26,
        18,
        500,
        INK,
        label("Your wallpaper", "Votre fond d’écran"),
    );
    if selected(h) == DEMO {
        line(
            180,
            14,
            8,
            400,
            MUTED,
            label(
                "Change source or timing at any time",
                "Changez de source ou de fréquence",
            ),
        );
        line(
            193,
            14,
            8,
            400,
            MUTED,
            label(
                "from the bird icon next to the clock.",
                "depuis l’oiseau près de l’horloge.",
            ),
        );
    } else {
        line(
            176,
            14,
            8,
            600,
            MUTED,
            label(
                "Server address  ·  HTTP or HTTPS",
                "Adresse du serveur  ·  HTTP ou HTTPS",
            ),
        );
    }
    EndPaint(h, &ps);
}

pub(super) unsafe fn draw(h: HWND, item: &DRAWITEMSTRUCT) {
    let dc = item.hDC;
    let r = item.rcItem;
    let id = item.CtlID as i32;
    let pressed = item.itemState & ODS_SELECTED != 0;
    let focus = item.itemState & (ODS_FOCUS | ODS_NOFOCUSRECT) == ODS_FOCUS;
    SetDCBrushColor(dc, color(PAPER));
    FillRect(dc, &r, GetStockObject(DC_BRUSH));
    let round = |n| rect(h, 0, 0, n, 0).right;
    if id == DEMO || id == SERVER {
        let active = selected(h) == id;
        rounded(
            dc,
            r,
            round(16),
            if active || focus { TEAL } else { LINE },
            if pressed {
                0xd4e7e2
            } else if active {
                0xe8f2ed
            } else {
                0xffffff
            },
        );
        let (title, subtitle) = if id == DEMO {
            (
                label("Offline demo", "Démo hors ligne"),
                label(
                    "Six illustrated scenes, no server needed.",
                    "Six planches illustrées, sans serveur.",
                ),
            )
        } else {
            (
                label("My Atlas", "Mon Atlas"),
                label(
                    "The birds heard in your garden.",
                    "Les oiseaux entendus dans votre jardin.",
                ),
            )
        };
        let radio = rect(h, 12, 17, 12, 12);
        rounded(
            dc,
            radio,
            round(12),
            if active { TEAL } else { 0x8ca19d },
            if active { TEAL } else { 0xffffff },
        );
        if active {
            rounded(dc, rect(h, 16, 21, 4, 4), round(4), 0xffffff, 0xffffff);
        }
        text(
            h,
            dc,
            rect(h, 34, 6, 191, 17),
            10,
            650,
            if active { TEAL } else { INK },
            title,
            false,
        );
        text(
            h,
            dc,
            rect(h, 34, 23, 191, 16),
            8,
            400,
            MUTED,
            subtitle,
            false,
        );
    } else {
        let action = id == IDOK;
        let fill = if pressed && action {
            0x064d49
        } else if action {
            TEAL
        } else {
            PAPER
        };
        rounded(dc, r, r.bottom, if action { TEAL } else { PAPER }, fill);
        text(
            h,
            dc,
            r,
            9,
            650,
            if action { 0xffffff } else { MUTED },
            if action {
                label("Apply wallpaper", "Appliquer au bureau")
            } else {
                label("Cancel", "Annuler")
            },
            true,
        );
    }
    if focus {
        let mut ring = r;
        InflateRect(&mut ring, -round(5), -round(4));
        DrawFocusRect(dc, &ring);
    }
}
