use image::{DynamicImage, GenericImageView};
use imageproc::template_matching::{match_template, MatchTemplateMethod};
use std::error::Error;
use std::sync::{Arc, RwLock};
use std::thread;
use std::time::Duration;
use lazy_static::lazy_static;

lazy_static! {
    pub static ref LATEST_FRAME: RwLock<Option<DynamicImage>> = RwLock::new(None);
    pub static ref WINDOW_OFFSET: RwLock<Option<(i32, i32)>> = RwLock::new(None);
}

pub struct CVEngine {}

impl CVEngine {
    pub fn new() -> Self {
        Self {}
    }

    pub fn start_capture_thread() {
        thread::spawn(|| {
            let mut borders_removed = false;

            loop {
                thread::sleep(Duration::from_millis(100)); // 10 FPS is plenty for strategy games
                
                if let Ok(windows) = xcap::Window::all() {
                    let target = windows.into_iter().find(|w| {
                        if let Ok(title) = w.title() {
                            let title = title.to_lowercase();
                            title.contains("lastwar") || title.contains("ckwlw") || title.contains("last-war") || title.contains("mumu") || title.contains("bluestacks")
                        } else {
                            false
                        }
                    });

                    if let Some(window) = target {
                        let win_id = window.id().unwrap();
                        
                        // Remove borders exactly once when found
                        if !borders_removed {
                            println!("[CV] Target window found (ID: {}). Stripping borders...", win_id);
                            let hints = "0x2, 0x0, 0x0, 0x0, 0x0"; // MWM_HINTS_DECORATIONS flag
                            
                            // wmctrl -i -r <id> -b toggle,undecorated
                            let _ = std::process::Command::new("wmctrl")
                                .args(["-i", "-r", &win_id.to_string(), "-b", "add,undecorated"])
                                .output();
                                
                            let _ = std::process::Command::new("xprop")
                                .args(["-id", &win_id.to_string(), "-f", "_MOTIF_WM_HINTS", "32c", "-set", "_MOTIF_WM_HINTS", hints])
                                .output();
                            
                            borders_removed = true;
                        }

                        // Update Position
                        {
                            let mut offset = WINDOW_OFFSET.write().unwrap();
                            *offset = Some((window.x().unwrap(), window.y().unwrap()));
                        }

                        // Update Image Cache
                        if let Ok(rgba) = window.capture_image() {
                            let dyn_img = DynamicImage::ImageRgba8(rgba);
                            let mut frame = LATEST_FRAME.write().unwrap();
                            *frame = Some(dyn_img);
                        }
                    } else {
                        // Target lost, might want to reset border removal status if we switch windows
                        borders_removed = false;
                        
                        // Optionally clear the cache so the bot blocks or fails fast
                        let mut frame = LATEST_FRAME.write().unwrap();
                        *frame = None;
                        
                        let mut offset = WINDOW_OFFSET.write().unwrap();
                        *offset = None;
                    }
                }
            }
        });
    }

    /// Fetches the latest cached frame, cropped to a specific region if provided
    pub fn get_cached_region(region: Option<(u32, u32, u32, u32)>) -> Result<DynamicImage, Box<dyn Error>> {
        let frame_lock = LATEST_FRAME.read().unwrap();
        if let Some(img) = &*frame_lock {
            if let Some((x, y, width, height)) = region {
                // Ensure boundaries are within the image size
                let img_width = img.width();
                let img_height = img.height();
                
                let crop_x = x.min(img_width);
                let crop_y = y.min(img_height);
                let crop_w = width.min(img_width - crop_x);
                let crop_h = height.min(img_height - crop_y);

                Ok(img.crop_imm(crop_x, crop_y, crop_w, crop_h))
            } else {
                Ok(img.clone())
            }
        } else {
            Err("No target window cached yet".into())
        }
    }

    /// Finds all occurrences of the template image inside the currently cached window frame
    pub fn find_all_on_screen(
        template_path: &str,
        confidence: f32,
        region: Option<(u32, u32, u32, u32)>,
        grayscale: bool
    ) -> Result<Vec<(u32, u32, u32, u32)>, Box<dyn Error>> {
        let screen = Self::get_cached_region(region)?;
        let template = image::open(template_path)?;

        let (screen_proc, template_proc) = if grayscale {
            (
                DynamicImage::ImageLuma8(screen.to_luma8()),
                DynamicImage::ImageLuma8(template.to_luma8())
            )
        } else {
            (screen, template.clone())
        };

        let result = match_template(
            &screen_proc.to_luma8(),
            &template_proc.to_luma8(),
            MatchTemplateMethod::CrossCorrelationNormalized
        );

        let mut matches = Vec::new();
        let (t_width, t_height) = template_proc.dimensions();
        let radius = 20u32; // deduplication radius

        for (x, y, pixel) in result.enumerate_pixels() {
            if pixel[0] >= confidence {
                // translate local region coords to overall window coords
                let (real_x, real_y) = if let Some(r) = region {
                    (x + r.0, y + r.1)
                } else {
                    (x, y)
                };

                let center_x = real_x + t_width / 2;
                let center_y = real_y + t_height / 2;

                // deduplicate
                let is_duplicate = matches.iter().any(|m: &(u32, u32, u32, u32)| {
                    let m_center_x = m.0 + m.2 / 2;
                    let m_center_y = m.1 + m.3 / 2;
                    
                    let dx = (center_x as i32 - m_center_x as i32).abs();
                    let dy = (center_y as i32 - m_center_y as i32).abs();
                    ((dx * dx + dy * dy) as f64).sqrt() < radius as f64
                });

                if !is_duplicate {
                    matches.push((real_x, real_y, t_width, t_height));
                }
            }
        }
        
        Ok(matches)
    }

    /// Extracts text from a specific region using ocrs (Neural Network).
    pub fn extract_text_from_region(region: (u32, u32, u32, u32), _whitelist: Option<&str>) -> Result<String, Box<dyn Error>> {
        let screen = Self::get_cached_region(Some(region))?;
        let ocr = crate::ocr::Ocr::new()?;
        let text = ocr.extract_text(&screen)?;
        
        let mut final_text = text.clone();
        if let Some(w) = _whitelist {
            final_text = final_text.chars().filter(|c| w.contains(*c)).collect();
        }
        
        Ok(final_text)
    }
}
