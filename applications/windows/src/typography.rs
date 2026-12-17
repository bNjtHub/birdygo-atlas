//! Draw single-line labels at native resolution on the completed back buffer.
use super::{rgb, wide};
use std::cell::RefCell;
use windows::{
    core::{w, Result},
    Win32::{
        Foundation::RECT,
        Graphics::{
            Direct2D::{Common::*, *},
            DirectWrite::*,
            Dxgi::Common::DXGI_FORMAT_B8G8R8A8_UNORM,
            Gdi::HDC,
        },
    },
};
use windows_sys::Win32::Graphics::Gdi as gdi;

#[derive(Default)]
pub(super) struct Label {
    pub x: i32,
    pub y: i32,
    pub size: i32,
    pub bold: bool,
    pub color: u32,
    pub text: Vec<u16>,
    // Centres the text in this many pixels from x. 0 keeps it left-aligned.
    pub width: i32,
    pub serif: bool,
}

struct Renderer {
    write: IDWriteFactory,
    target: ID2D1DCRenderTarget,
    brush: ID2D1SolidColorBrush,
    formats: Vec<(i32, bool, bool, IDWriteTextFormat)>,
}
impl Renderer {
    unsafe fn new() -> Result<Self> {
        let factory: ID2D1Factory = D2D1CreateFactory(D2D1_FACTORY_TYPE_SINGLE_THREADED, None)?;
        let write = DWriteCreateFactory(DWRITE_FACTORY_TYPE_SHARED)?;
        let target = factory.CreateDCRenderTarget(&D2D1_RENDER_TARGET_PROPERTIES {
            r#type: D2D1_RENDER_TARGET_TYPE_SOFTWARE,
            pixelFormat: D2D1_PIXEL_FORMAT {
                format: DXGI_FORMAT_B8G8R8A8_UNORM,
                alphaMode: D2D1_ALPHA_MODE_IGNORE,
            },
            dpiX: 96.,
            dpiY: 96.,
            ..Default::default()
        })?;
        // Subpixel color fringes are undesirable on translucent, fading surfaces.
        target.SetTextAntialiasMode(D2D1_TEXT_ANTIALIAS_MODE_GRAYSCALE);
        let brush = target.CreateSolidColorBrush(&D2D1_COLOR_F::default(), None)?;
        Ok(Self {
            write,
            target,
            brush,
            formats: Vec::new(),
        })
    }
    unsafe fn render(
        &mut self,
        dc: HDC,
        width: i32,
        height: i32,
        scale: f32,
        labels: &[Label],
    ) -> Result<()> {
        self.target.BindDC(
            dc,
            &RECT {
                left: 0,
                top: 0,
                right: width,
                bottom: height,
            },
        )?;
        let px = |n: i32| (n as f32 * scale).round();
        for l in labels {
            let size = px(l.size) as i32;
            if !self
                .formats
                .iter()
                .any(|(s, b, f, _)| (*s, *b, *f) == (size, l.bold, l.serif))
            {
                let weight = if l.bold {
                    DWRITE_FONT_WEIGHT_SEMI_BOLD
                } else {
                    DWRITE_FONT_WEIGHT_NORMAL
                };
                let format = self.write.CreateTextFormat(
                    if l.serif {
                        w!("Georgia")
                    } else {
                        w!("Segoe UI")
                    },
                    None,
                    weight,
                    DWRITE_FONT_STYLE_NORMAL,
                    DWRITE_FONT_STRETCH_NORMAL,
                    size as f32,
                    w!(""),
                )?;
                format.SetWordWrapping(DWRITE_WORD_WRAPPING_NO_WRAP)?;
                self.formats.push((size, l.bold, l.serif, format));
            }
        }
        self.target.BeginDraw();
        for l in labels {
            let (.., format) = self
                .formats
                .iter()
                .find(|(s, b, f, _)| (*s, *b, *f) == (px(l.size) as i32, l.bold, l.serif))
                .unwrap();
            let _ = format.SetTextAlignment(if l.width > 0 {
                DWRITE_TEXT_ALIGNMENT_CENTER
            } else {
                DWRITE_TEXT_ALIGNMENT_LEADING
            });
            let ch = |shift: u32| ((l.color >> shift) & 255) as f32 / 255.;
            self.brush.SetColor(&D2D1_COLOR_F {
                r: ch(16),
                g: ch(8),
                b: ch(0),
                a: 1.,
            });
            self.target.DrawText(
                &l.text,
                format,
                &D2D_RECT_F {
                    left: px(l.x),
                    top: px(l.y),
                    right: if l.width > 0 {
                        px(l.x + l.width)
                    } else {
                        width as f32
                    },
                    bottom: height as f32,
                },
                &self.brush,
                D2D1_DRAW_TEXT_OPTIONS_NONE,
                DWRITE_MEASURING_MODE_NATURAL,
            );
        }
        self.target.EndDraw(None, None)
    }
}

thread_local! {static RENDERER:RefCell<Option<Renderer>>=const{RefCell::new(None)};}

pub(super) unsafe fn draw(
    dc: gdi::HDC,
    width: i32,
    height: i32,
    scale: f32,
    labels: &[Label],
) -> bool {
    if labels.is_empty() {
        return true;
    }
    let ok = RENDERER.with(|slot| {
        let mut r = slot.borrow_mut();
        if r.is_none() {
            *r = Renderer::new().ok();
        }
        let ok = r.as_mut().is_some_and(|renderer| {
            renderer
                .render(HDC(dc), width, height, scale, labels)
                .is_ok()
        });
        if !ok {
            *r = None;
        }
        ok
    });
    #[cfg(test)]
    assert!(ok, "DirectWrite unavailable");
    if ok {
        return true;
    }
    // A render target can be lost when displays change. Keep the menu readable.
    let px = |n: i32| (n as f32 * scale).round() as i32;
    gdi::SetBkMode(dc, gdi::TRANSPARENT as _);
    for l in labels {
        let font = gdi::CreateFontW(
            -px(l.size),
            0,
            0,
            0,
            if l.bold { 600 } else { 400 },
            0,
            0,
            0,
            1,
            0,
            0,
            gdi::ANTIALIASED_QUALITY as _,
            0,
            wide("Segoe UI").as_ptr(),
        );
        let prev = gdi::SelectObject(dc, font);
        gdi::SetTextColor(dc, rgb(l.color));
        let drawn = gdi::TextOutW(dc, px(l.x), px(l.y), l.text.as_ptr(), l.text.len() as i32);
        gdi::SelectObject(dc, prev);
        gdi::DeleteObject(font);
        if drawn == 0 {
            return false;
        }
    }
    true
}
