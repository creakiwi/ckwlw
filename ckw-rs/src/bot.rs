use enigo::{Enigo, Mouse, Keyboard, Settings, Axis, Direction, Key};
use pyo3::prelude::*;
use std::fs;
use std::sync::{Arc, Mutex};
use crate::cv::CVEngine;

lazy_static::lazy_static! {
    pub static ref PYTHON_LOGS: Arc<Mutex<Vec<String>>> = Arc::new(Mutex::new(Vec::new()));
}

#[pyclass]
pub struct PyLogger;

#[pymethods]
impl PyLogger {
    pub fn write(&self, text: &str) {
        let text = text.replace('\r', "");
        if text == "\n" || text.is_empty() { return; }
        if let Ok(mut logs) = PYTHON_LOGS.lock() {
            // Split by newline and add
            for line in text.split('\n') {
                if !line.is_empty() {
                    logs.push(line.to_string());
                }
            }
            if logs.len() > 200 {
                let overflow = logs.len() - 200;
                logs.drain(0..overflow);
            }
        }
    }

    pub fn flush(&self) {}
}

#[pyclass]
pub struct BotContext {
    enigo: Enigo,
}

#[pymethods]
impl BotContext {
    #[new]
    pub fn new() -> Self {
        let enigo = Enigo::new(&Settings::default()).unwrap();
        BotContext { enigo }
    }

    pub fn click(&mut self, mut x: i32, mut y: i32) {
        if let Ok(guard) = crate::cv::WINDOW_OFFSET.read() {
            if let Some((win_x, win_y)) = *guard {
                x += win_x;
                y += win_y;
            }
        }
        self.enigo.move_mouse(x, y, enigo::Coordinate::Abs).unwrap();
        let _ = self.enigo.button(enigo::Button::Left, enigo::Direction::Click);
    }

    pub fn move_mouse(&mut self, mut x: i32, mut y: i32) {
        if let Ok(guard) = crate::cv::WINDOW_OFFSET.read() {
            if let Some((win_x, win_y)) = *guard {
                x += win_x;
                y += win_y;
            }
        }
        self.enigo.move_mouse(x, y, enigo::Coordinate::Abs).unwrap();
    }

    pub fn drag_mouse(&mut self, mut start_x: i32, mut start_y: i32, mut end_x: i32, mut end_y: i32, duration_sec: f32) {
        if let Ok(guard) = crate::cv::WINDOW_OFFSET.read() {
            if let Some((win_x, win_y)) = *guard {
                start_x += win_x;
                start_y += win_y;
                end_x += win_x;
                end_y += win_y;
            }
        }
        self.enigo.move_mouse(start_x, start_y, enigo::Coordinate::Abs).unwrap();
        let _ = self.enigo.button(enigo::Button::Left, enigo::Direction::Press);
        std::thread::sleep(std::time::Duration::from_secs_f32(duration_sec));
        self.enigo.move_mouse(end_x, end_y, enigo::Coordinate::Abs).unwrap();
        let _ = self.enigo.button(enigo::Button::Left, enigo::Direction::Release);
    }

    pub fn scroll(&mut self, steps: i32) {
        let _ = self.enigo.scroll(steps, Axis::Vertical);
    }

    pub fn press_key(&mut self, key: &str) {
        // Simple mapping, can be expanded
        let enigo_key = match key.to_lowercase().as_str() {
            "esc" => Key::Escape,
            "enter" => Key::Return,
            "space" => Key::Space,
            _ => { return; }
        };
        let _ = self.enigo.key(enigo_key, Direction::Click);
    }

    pub fn wait(&self, seconds: f32) {
        std::thread::sleep(std::time::Duration::from_secs_f32(seconds));
    }

    pub fn find_image(&self, path: &str, confidence: f32, region: Option<(u32, u32, u32, u32)>, grayscale: Option<bool>) -> Option<(i32, i32)> {
        let grayscale = grayscale.unwrap_or(true);
        match CVEngine::find_all_on_screen(path, confidence, region, grayscale) {
            Ok(matches) if !matches.is_empty() => Some((
                (matches[0].0 + matches[0].2 / 2) as i32,
                (matches[0].1 + matches[0].3 / 2) as i32,
            )),
            Err(e) => {
                if let Ok(mut logs) = crate::bot::PYTHON_LOGS.lock() {
                    logs.push(format!("[CV] Error find_image ({}): {}", path, e));
                }
                None
            }
            _ => None,
        }
    }

    pub fn find_all_images(&self, path: &str, confidence: f32, region: Option<(u32, u32, u32, u32)>, grayscale: Option<bool>) -> Vec<(u32, u32, u32, u32)> {
        let grayscale = grayscale.unwrap_or(true);
        match CVEngine::find_all_on_screen(path, confidence, region, grayscale) {
            Ok(matches) => matches,
            Err(e) => {
                if let Ok(mut logs) = crate::bot::PYTHON_LOGS.lock() {
                    logs.push(format!("[CV] Error find_all_images ({}): {}", path, e));
                }
                Vec::new()
            }
        }
    }

    pub fn extract_text_from_region(&self, x: u32, y: u32, w: u32, h: u32, whitelist: Option<&str>) -> String {
        match CVEngine::extract_text_from_region((x, y, w, h), whitelist) {
            Ok(text) => text,
            _ => String::new(),
        }
    }
}

impl BotContext {
    pub fn run_python_script(&self, path: &str) -> Result<(), Box<dyn std::error::Error>> {
        let code = std::fs::read_to_string(path)?;
        self.run_python_script_str(&code)
    }

    pub fn run_python_script_str(&self, code: &str) -> Result<(), Box<dyn std::error::Error>> {
        pyo3::Python::initialize();
        Python::try_attach(|py| -> Result<(), PyErr> {
            let sys = py.import("sys")?;
            let syspath = sys.getattr("path")?;
            let scripts_dir = std::env::current_dir().unwrap().join("scripts");
            syspath.call_method1("insert", (0, scripts_dir.to_str().unwrap()))?;

            let bot_cell = Py::new(py, BotContext { enigo: Enigo::new(&Settings::default()).unwrap() })?;
            let logger_cell = Py::new(py, PyLogger {})?;
            
            let globals = pyo3::types::PyDict::new(py);
            globals.set_item("bot", bot_cell)?;
            sys.setattr("stdout", logger_cell.clone_ref(py))?;
            sys.setattr("stderr", logger_cell)?;

            let c_code = std::ffi::CString::new(code).unwrap();
            py.run(&c_code, Some(&globals), None)?;
            Ok(())
        }).unwrap()?;
        Ok(())
    }
}
