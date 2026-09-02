#[test]
fn test_bot_python() {
    let mut bot = crate::bot::BotContext::new();
    let res = bot.run_python_script_str(
        "from LastWarLegacy import LastWarLegacy\nlwl = LastWarLegacy(bot)\nprint('Success!')"
    );
    if let Err(e) = res {
        panic!("Python error: {}", e);
    }
}
