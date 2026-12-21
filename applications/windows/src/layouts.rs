use super::*;
use std::sync::Mutex;

static REQUEST: AtomicU32 = AtomicU32::new(0);
static WORKER: Mutex<()> = Mutex::new(());
static IMAGE: Mutex<Option<std::result::Result<image::RgbaImage, bool>>> = Mutex::new(None);

fn preview(index: usize) -> Result<image::RgbaImage> {
    let (w, h, area) = screen()?;
    let raw = match source::configured()? {
        Some(url) => download(&wallpaper_url(&url, area, index), |_, _| {})?,
        None => source::preview_plate(index),
    };
    let png = render(&raw, w, h, area)?;
    let mut image = image::load_from_memory(&png)?
        .thumbnail(620, 348)
        .into_rgba8();
    for pixel in image.pixels_mut() {
        pixel.0.swap(0, 2);
    }
    Ok(image)
}

pub fn request(hwnd: HWND, index: usize) {
    let id = REQUEST.fetch_add(1, R).wrapping_add(1);
    *IMAGE.lock().unwrap() = None;
    let handle = hwnd as usize;
    thread::spawn(move || {
        // Don't queue a render for every click while the NAS is busy.
        let _guard = WORKER.lock().unwrap();
        if REQUEST.load(R) != id {
            return;
        }
        let result = preview(index).map_err(|e| e.to_string() == "Update Atlas server");
        let mut slot = IMAGE.lock().unwrap();
        if REQUEST.load(R) == id {
            *slot = Some(result);
            drop(slot);
            unsafe {
                InvalidateRect(handle as HWND, null(), 0);
            }
        }
    });
}

pub fn ready() -> bool {
    matches!(*IMAGE.lock().unwrap(), Some(Ok(_)))
}

pub fn hit(x: i32, y: i32) -> i32 {
    match (x, y) {
        (12..=65, 8..=49) => 0,
        (22..=331, 242..=315) => 1 + (y - 242) / 37 * 2 + (x - 22) / 155,
        (22..=331, 352..=393) => 5,
        _ => -1,
    }
}

pub fn draw(c: &Canvas, ui: Popup) {
    let choices = [
        (
            label("Classic", "Classique"),
            label(
                "Follows your Atlas settings",
                "Suit les réglages de ton Atlas",
            ),
        ),
        (
            label("Desktop", "Bureau Windows"),
            label(
                "Space for icons on the left",
                "Espace à gauche pour les icônes",
            ),
        ),
        (
            "Panorama",
            label(
                "All birds share the page",
                "Tous les oiseaux au même niveau",
            ),
        ),
        (
            label("Field guide", "Planche ornitho."),
            label(
                "Numbered birds with a separate key",
                "Oiseaux numérotés et légende séparée",
            ),
        ),
    ];
    if ui.hover == 0 {
        c.round(14, 9, 36, 36, 9, 0x305463);
    }
    c.icon(Glyph::Left, 32, 27, WHITE);
    c.text(
        58,
        15,
        17,
        true,
        WHITE,
        label("Wallpaper layout", "Disposition du fond"),
    );
    let image = IMAGE.lock().unwrap();
    let enabled = matches!(*image, Some(Ok(_))) && !STATUS.get().busy();
    c.round(20, 53, 314, 178, 8, 0x23394c);
    match image.as_ref() {
        Some(Ok(img)) => c.thumbnail(img),
        Some(Err(old)) => c.centered(
            132,
            W,
            13,
            AMBER,
            if *old {
                label("Update your Atlas server", "Mets à jour ton serveur Atlas")
            } else {
                label(
                    "Preview unavailable · try again",
                    "Aperçu indisponible · réessaie",
                )
            },
        ),
        None => c.centered(
            132,
            W,
            13,
            SOFT,
            label("Loading preview…", "Chargement de l’aperçu…"),
        ),
    }
    drop(image);
    for (i, (name, _)) in choices.iter().enumerate() {
        let x = 22 + 155 * (i as i32 % 2);
        let y = 242 + 37 * (i as i32 / 2);
        let selected = ui.layout == i;
        let hover = ui.hover == i as i32 + 1;
        c.round(
            x + 1,
            y,
            151,
            33,
            8,
            if hover {
                0x385b6d
            } else if selected {
                0x26525b
            } else {
                0x23394c
            },
        );
        if selected {
            c.round(x + 8, y + 13, 6, 6, 3, TEAL);
        }
        c.text(
            x + 19,
            y + 7,
            13,
            selected,
            if selected { TEAL } else { WHITE },
            name,
        );
    }
    c.centered(321, W, 12, SOFT, choices[ui.layout].1);
    c.round(
        22,
        352,
        310,
        40,
        10,
        if !enabled {
            0x304353
        } else if ui.hover == 5 {
            0xa8f1e7
        } else {
            TEAL
        },
    );
    c.centered(
        362,
        W,
        14,
        if enabled { BG } else { SOFT },
        label("Apply", "Appliquer"),
    );
}

#[test]
fn targets() {
    for (i, (x, y)) in [
        (32, 27),
        (85, 255),
        (232, 255),
        (85, 294),
        (232, 294),
        (180, 370),
    ]
    .into_iter()
    .enumerate()
    {
        assert_eq!(hit(x, y), i as i32);
    }
    assert_eq!(hit(120, 120), -1);
}

#[test]
fn gallery_paints_the_image_inside_its_frame() {
    unsafe {
        let dc = GetDC(null_mut());
        let mut shown = false;
        *IMAGE.lock().unwrap() = Some(Ok(image::RgbaImage::from_pixel(
            620,
            348,
            image::Rgba([42, 87, 211, 255]),
        )));
        let ui = Popup {
            gallery: true,
            layout: 1,
            ..Default::default()
        };
        Canvas::compose(
            dc,
            W,
            H,
            W,
            H,
            |c| draw(c, ui),
            |frame| {
                let p = GetPixel(frame, 177, 142);
                assert!(p & 255 > 190 && (p >> 16) & 255 < 60);
                shown = true;
            },
        );
        ReleaseDC(null_mut(), dc);
        assert!(shown);
        *IMAGE.lock().unwrap() = None;
    }
}
