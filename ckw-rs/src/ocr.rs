use ocrs::{OcrEngine, OcrEngineParams, OcrInput};
use rten::Model;
use image::DynamicImage;
use std::error::Error;

static DETECTION_MODEL: &[u8] = include_bytes!("../assets/models/text-detection.rten");
static RECOGNITION_MODEL: &[u8] = include_bytes!("../assets/models/text-recognition.rten");

pub struct Ocr {
    engine: OcrEngine,
}

impl Ocr {
    pub fn new() -> Result<Self, Box<dyn Error>> {
        let engine = OcrEngine::new(OcrEngineParams {
            detection_model: Some(Model::load_static_slice(DETECTION_MODEL)?),
            recognition_model: Some(Model::load_static_slice(RECOGNITION_MODEL)?),
            ..Default::default()
        })?;
        Ok(Self { engine })
    }

    pub fn extract_text(&self, img: &DynamicImage) -> Result<String, Box<dyn Error>> {
        let rgb = img.to_rgb8();
        let (width, height) = rgb.dimensions();
        let rgb_raw = rgb.into_raw();
        let img_source = ocrs::ImageSource::from_bytes(&rgb_raw, (width, height))?;
        
        let ocr_image = self.engine.prepare_input(img_source)?;
        let word_rects = self.engine.detect_words(&ocr_image)?;
        let line_rects = self.engine.find_text_lines(&ocr_image, &word_rects);
        let lines = self.engine.recognize_text(&ocr_image, &line_rects)?;
        
        let mut result = String::new();
        for line_opt in lines {
            if let Some(line) = line_opt {
                result.push_str(&line.to_string());
                result.push('\n');
            }
        }
        
        Ok(result.trim().to_string())
    }
}
