//! Double-buffered, supersampled drawing in logical pixels.
use super::*;
use std::time::Instant;
use windows_sys::Win32::Graphics::Gdi::*;

pub const BG: u32 = 0x192a3c;
pub const WHITE: u32 = 0xf5f7f6;
pub const SOFT: u32 = 0xbcccd8;
pub const TEAL: u32 = 0x7de0d6;
pub const AMBER: u32 = 0xffb773;
pub const TICK: usize = 11;
pub fn now() -> u64 {
    static START: std::sync::OnceLock<Instant> = std::sync::OnceLock::new();
    START.get_or_init(Instant::now).elapsed().as_millis() as u64
}
pub fn ease(t: f32) -> f32 {
    let x = t.clamp(0., 1.);
    x * x * (3. - 2. * x)
}
pub fn blend(a: u32, b: u32, t: f32) -> u32 {
    let mut c = 0;
    for n in [0, 8, 16] {
        let x = ((a >> n) & 255) as f32;
        let y = ((b >> n) & 255) as f32;
        c |= ((x + (y - x) * t).round() as u32) << n;
    }
    c
}
fn rgb(c: u32) -> u32 {
    c.swap_bytes() >> 8
}
pub unsafe fn area() -> RECT {
    let mut a = RECT {
        left: 0,
        top: 0,
        right: GetSystemMetrics(SM_CXSCREEN),
        bottom: GetSystemMetrics(SM_CYSCREEN),
    };
    SystemParametersInfoW(SPI_GETWORKAREA, 0, &mut a as *mut _ as _, 0);
    a
}
pub unsafe fn position(hwnd: HWND, x: i32, y: i32, w: i32, h: i32, r: i32, alpha: f32) {
    let region = CreateRoundRectRgn(0, 0, w + 1, h + 1, r * 2, r * 2);
    if !region.is_null() && SetWindowRgn(hwnd, region, 0) == 0 {
        DeleteObject(region);
    }
    SetLayeredWindowAttributes(hwnd, 0, (alpha * 250.).round() as u8, LWA_ALPHA);
    SetWindowPos(
        hwnd,
        HWND_TOPMOST,
        x,
        y,
        w,
        h,
        SWP_NOACTIVATE | SWP_SHOWWINDOW,
    );
    InvalidateRect(hwnd, null(), 0);
}
pub struct Canvas {
    dc: HDC,
}
impl Canvas {
    pub unsafe fn paint(hwnd: HWND, w: i32, h: i32, draw: impl FnOnce(&Self)) {
        let mut ps = std::mem::zeroed();
        let dst = BeginPaint(hwnd, &mut ps);
        let mut r = std::mem::zeroed();
        GetClientRect(hwnd, &mut r);
        let dc = CreateCompatibleDC(dst);
        let bmp = CreateCompatibleBitmap(dst, w * 2, h * 2);
        let prev = SelectObject(dc, bmp);
        if !prev.is_null() {
            let c = Self { dc };
            for n in 0..h {
                c.rect(0, n, w, 1, blend(0x213649, 0x111e2f, n as f32 / h as f32));
            }
            draw(&c);
            SetStretchBltMode(dst, HALFTONE);
            SetBrushOrgEx(dst, 0, 0, null_mut());
            StretchBlt(
                dst,
                0,
                0,
                r.right,
                r.bottom,
                dc,
                0,
                0,
                w * 2,
                h * 2,
                SRCCOPY,
            );
            SelectObject(dc, prev);
        }
        DeleteObject(bmp);
        DeleteDC(dc);
        EndPaint(hwnd, &ps);
    }
    pub fn rect(&self, x: i32, y: i32, w: i32, h: i32, color: u32) {
        if w < 1 || h < 1 {
            return;
        }
        unsafe {
            let brush = GetStockObject(DC_BRUSH);
            SetDCBrushColor(self.dc, rgb(color));
            FillRect(
                self.dc,
                &RECT {
                    left: x * 2,
                    top: y * 2,
                    right: (x + w) * 2,
                    bottom: (y + h) * 2,
                },
                brush,
            );
        }
    }
    pub fn round(&self, x: i32, y: i32, w: i32, h: i32, r: i32, color: u32) {
        unsafe {
            let before = SelectObject(self.dc, GetStockObject(DC_BRUSH));
            let pen = SelectObject(self.dc, GetStockObject(NULL_PEN));
            SetDCBrushColor(self.dc, rgb(color));
            RoundRect(
                self.dc,
                x * 2,
                y * 2,
                (x + w) * 2,
                (y + h) * 2,
                4 * r,
                4 * r,
            );
            SelectObject(self.dc, pen);
            SelectObject(self.dc, before);
        }
    }
    pub fn text(&self, x: i32, y: i32, size: i32, bold: bool, color: u32, text: &str) {
        unsafe {
            let font = CreateFontW(
                -size * 2,
                0,
                0,
                0,
                if bold { 600 } else { 400 },
                0,
                0,
                0,
                1,
                0,
                0,
                4,
                0,
                wide("Segoe UI").as_ptr(),
            );
            let prev = SelectObject(self.dc, font);
            SetBkMode(self.dc, TRANSPARENT as _);
            SetTextColor(self.dc, rgb(color));
            let s = wide(text);
            TextOutW(self.dc, x * 2, y * 2, s.as_ptr(), s.len() as i32 - 1);
            SelectObject(self.dc, prev);
            DeleteObject(font);
        }
    }
    pub fn line(&self, pts: &[(i32, i32)], color: u32) {
        unsafe {
            let pen = CreatePen(PS_SOLID, 3, rgb(color));
            let old = SelectObject(self.dc, pen);
            let p: Vec<_> = pts
                .iter()
                .map(|&(x, y)| POINT { x: 2 * x, y: 2 * y })
                .collect();
            Polyline(self.dc, p.as_ptr(), p.len() as _);
            SelectObject(self.dc, old);
            DeleteObject(pen);
        }
    }
    pub fn logo(&self, x: i32, y: i32, n: i32) {
        unsafe {
            let icon = LoadImageW(
                GetModuleHandleW(null()),
                1usize as _,
                IMAGE_ICON,
                n * 2,
                n * 2,
                LR_SHARED,
            );
            DrawIconEx(
                self.dc,
                x * 2,
                y * 2,
                icon,
                n * 2,
                n * 2,
                0,
                null_mut(),
                DI_NORMAL,
            );
        }
    }
}
