use super::*;
use std::cell::Cell;
use windows_sys::Win32::Graphics::Gdi::*;

#[derive(Clone, Copy, PartialEq, Debug)]
#[repr(usize)]
pub enum State {
    Download,
    Preparing,
    Applied,
    Same,
    Failed,
    Demo,
    Finished,
    Unavailable,
}
use State::*;
impl State {
    pub fn busy(self) -> bool {
        matches!(self, Download | Preparing | Demo)
    }
    pub fn text(self) -> &'static str {
        match self {
            Download => label("Downloading collage…", "Téléchargement du collage…"),
            Preparing => label("Preparing wallpaper…", "Préparation du fond d’écran…"),
            Applied => label("Wallpaper updated", "Fond d’écran actualisé"),
            Same => label("Checked · no change", "Vérifié · image déjà à jour"),
            Failed => label("Refresh failed", "Échec de l’actualisation"),
            Demo => label("Fade preview…", "Aperçu du fondu…"),
            Finished => label("Preview complete", "Aperçu terminé"),
            Unavailable => label("Fade unavailable", "Fondu indisponible"),
        }
    }
}
thread_local! {
    pub static STATUS:Cell<State>=const {Cell::new(Download)};
}
pub const HIDE: usize = 2;
unsafe fn card_region(width: i32, height: i32, diameter: i32) -> HRGN {
    CreateRoundRectRgn(0, 0, width + 1, height + 1, diameter, diameter)
}
pub unsafe fn show(hwnd: HWND) {
    let state = STATUS.get();
    KillTimer(hwnd, HIDE);
    let mut area = RECT {
        left: 0,
        top: 0,
        right: GetSystemMetrics(SM_CXSCREEN),
        bottom: GetSystemMetrics(SM_CYSCREEN),
    };
    SystemParametersInfoW(SPI_GETWORKAREA, 0, &mut area as *mut _ as _, 0);
    let dpi = GetDpiForWindow(hwnd) as i32;
    let px = |n: i32| (n * dpi + 48) / 96;
    // Clip the whole window, including the accent stripe, before showing it.
    let region = card_region(px(330), px(80), px(24));
    if !region.is_null() && SetWindowRgn(hwnd, region, 0) == 0 {
        // Windows only takes ownership on success.
        DeleteObject(region);
    }
    SetWindowPos(
        hwnd,
        HWND_TOPMOST,
        area.right - px(346),
        area.bottom - px(96),
        px(330),
        px(80),
        SWP_NOACTIVATE | SWP_SHOWWINDOW,
    );
    InvalidateRect(hwnd, null(), 0);
    UpdateWindow(hwnd);
    if !state.busy() {
        SetTimer(hwnd, HIDE, 3500, None);
    }
}
pub unsafe fn paint(hwnd: HWND) {
    let mut ps: PAINTSTRUCT = std::mem::zeroed();
    let dc = BeginPaint(hwnd, &mut ps);
    let state = STATUS.get();
    let dpi = GetDpiForWindow(hwnd) as i32;
    let px = |n: i32| (n * dpi + 48) / 96;
    let mut rect = std::mem::zeroed();
    GetClientRect(hwnd, &mut rect);
    let fill = |r: &RECT, color| {
        let brush = CreateSolidBrush(color);
        FillRect(dc, r, brush);
        DeleteObject(brush);
    };
    fill(&rect, 0x3a2313);
    let color = match state {
        Failed | Unavailable => 0x8796ff,
        s if s.busy() => 0x42c5f4,
        _ => 0xccc34f,
    };
    rect.right = px(4);
    fill(&rect, color);
    let size = px(40);
    let icon = LoadImageW(
        GetModuleHandleW(null()),
        1usize as _,
        IMAGE_ICON,
        size,
        size,
        LR_SHARED,
    );
    DrawIconEx(
        dc,
        px(14),
        px(20),
        icon,
        size,
        size,
        0,
        null_mut(),
        DI_NORMAL,
    );
    SetBkMode(dc, TRANSPARENT as i32);
    for (text, y, height, weight, ink) in [
        (TITLE, 16, 13, 500, color),
        (state.text(), 38, 16, 600, 0xecf1ee),
    ] {
        let font = CreateFontW(
            -px(height),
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
            5,
            0,
            wide("Segoe UI").as_ptr(),
        );
        let previous = SelectObject(dc, font);
        SetTextColor(dc, ink);
        let s = wide(text);
        TextOutW(dc, px(66), px(y), s.as_ptr(), s.len() as i32 - 1);
        SelectObject(dc, previous);
        DeleteObject(font);
    }
    EndPaint(hwnd, &ps);
}

#[test]
fn all_four_corners_are_clipped_at_each_scale() {
    unsafe {
        for scale in [1, 2, 3] {
            let (w, h) = (330 * scale, 80 * scale);
            let r = card_region(w, h, 24 * scale);
            assert!(!r.is_null());
            for x in [0, w - 1] {
                for y in [0, h - 1] {
                    assert_eq!(PtInRegion(r, x, y), 0);
                }
                assert_ne!(PtInRegion(r, x, h / 2), 0);
            }
            assert_ne!(PtInRegion(r, w / 2, h / 2), 0);
            DeleteObject(r);
        }
    }
}
#[test]
fn only_progress_states_keep_the_card_open() {
    for s in [Download, Preparing, Demo] {
        assert!(s.busy());
    }
    for s in [Same, Applied, Failed, Finished, Unavailable] {
        assert!(!s.busy());
    }
    assert_ne!(Same.text(), Applied.text());
}
