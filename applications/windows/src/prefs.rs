use super::*;
use std::sync::atomic::AtomicBool;

pub const LAYOUTS: [&str; 4] = ["default", "desktop", "panorama", "plate"];
pub static LAYOUT: AtomicU32 = AtomicU32::new(0);

fn layout_id(value: &str) -> u32 {
    LAYOUTS.iter().position(|v| *v == value).unwrap_or(0) as u32
}

#[test]
fn old_preferences_keep_the_frame_layout() {
    assert_eq!(layout_id("unknown"), 0);
    for (i, key) in LAYOUTS.iter().enumerate() {
        assert_eq!(layout_id(key), i as u32);
    }
}

pub static MOTION: AtomicBool = AtomicBool::new(true);
pub static BARS: AtomicBool = AtomicBool::new(true);
pub static QUIET: AtomicBool = AtomicBool::new(true);
pub static DURATION: AtomicU32 = AtomicU32::new(1800);
pub const SPEEDS: [u32; 3] = [1200, 1800, 2400];

pub fn animated() -> bool {
    let mut enabled = 0i32;
    if MOTION.load(Ordering::Relaxed) {
        unsafe {
            SystemParametersInfoW(
                SPI_GETCLIENTAREAANIMATION,
                0,
                &mut enabled as *mut _ as _,
                0,
            );
        }
    }
    enabled != 0
}
pub fn load() {
    for line in fs::read_to_string("preferences.txt")
        .unwrap_or_default()
        .lines()
    {
        let Some((key, value)) = line.split_once('=') else {
            continue;
        };
        match key {
            "layout" => LAYOUT.store(layout_id(value), Ordering::Relaxed),
            "fade" => {
                if let Ok(n) = value.parse() {
                    if SPEEDS.contains(&n) {
                        DURATION.store(n, Ordering::Relaxed)
                    }
                }
            }
            "motion" => MOTION.store(value != "false", Ordering::Relaxed),
            "tray" => BARS.store(value != "false", Ordering::Relaxed),
            "quiet" => QUIET.store(value != "false", Ordering::Relaxed),
            _ => (),
        }
    }
}
pub fn save() -> io::Result<()> {
    let r = Ordering::Relaxed;
    fs::write(
        "preferences.tmp",
        format!(
            "fade={}\nmotion={}\ntray={}\nquiet={}\nlayout={}\n",
            DURATION.load(r),
            MOTION.load(r),
            BARS.load(r),
            QUIET.load(r),
            LAYOUTS[LAYOUT.load(r) as usize]
        ),
    )?;
    fs::rename("preferences.tmp", "preferences.txt")
}
