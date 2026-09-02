use std::fs;
use std::path::Path;

mod config;
mod bot;
mod cv;
pub mod ocr;
pub mod tui;

use config::SequenceConfig;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    println!("Starting Last War Bot (Rust Edition)");

    // Start background window capture thread
    crate::cv::CVEngine::start_capture_thread();
    
    // Give it a moment to find the window and grab the first frame
    std::thread::sleep(std::time::Duration::from_millis(500));

    let (tx, rx) = std::sync::mpsc::channel();
    
    // Spawn Python Worker
    std::thread::spawn(move || {
        let mut bot = bot::BotContext::new();
        // pre-load the script environment
        if let Err(e) = bot.run_python_script("scripts/ck_bot_port.py") {
            println!("Failed to load ck_bot_port: {}", e);
        }
        
        while let Ok(action) = rx.recv() {
            let log_error = |res: Result<(), Box<dyn std::error::Error>>| {
                if let Err(e) = res {
                    if let Ok(mut logs) = bot::PYTHON_LOGS.lock() {
                        logs.push(format!("Execution Error: {}", e));
                    }
                }
            };
            
            match action {
                tui::BotAction::Quit => break,
                tui::BotAction::DumbInspect => {
                    log_error(bot.run_python_script_str(
                        "from LastWarLegacy import LastWarLegacy; lwl = LastWarLegacy(bot); lwl.inspect_map_dumb()"
                    ));
                },
                tui::BotAction::TasksDumbCrown => {
                    log_error(bot.run_python_script_str(
                        "from LastWarLegacy import LastWarLegacy; lwl = LastWarLegacy(bot); lwl.tasks_dumb_crown(1502, 200, 20, 10)"
                    ));
                },
                tui::BotAction::Record => {
                    log_error(bot.run_python_script_str(
                        "from LastWarLegacy import LastWarLegacy; lwl = LastWarLegacy(bot); lwl.record(1502, 20, 10)"
                    ));
                },
                tui::BotAction::Update => {
                    log_error(bot.run_python_script_str(
                        "from LastWarLegacy import LastWarLegacy; lwl = LastWarLegacy(bot); lwl.update(1502, 0)"
                    ));
                }
            }
        }
    });

    // Run TUI on Main Thread
    tui::run_tui(tx)?;

    Ok(())
}
