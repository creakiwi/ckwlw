use crossterm::{
    event::{self, DisableMouseCapture, EnableMouseCapture, Event, KeyCode},
    execute,
    terminal::{disable_raw_mode, enable_raw_mode, EnterAlternateScreen, LeaveAlternateScreen},
};
use ratatui::{
    backend::{Backend, CrosstermBackend},
    layout::{Constraint, Direction, Layout},
    style::{Color, Modifier, Style},
    widgets::{Block, Borders, List, ListItem, ListState, Paragraph},
    Terminal,
};
use std::{error::Error, io, sync::mpsc::Sender};

pub enum BotAction {
    DumbInspect,
    TasksDumbCrown,
    Record,
    Update,
    Quit,
}

pub struct App {
    pub state: ListState,
    pub items: Vec<(&'static str, BotAction)>,
    pub action_tx: Sender<BotAction>,
}

impl App {
    pub fn new(action_tx: Sender<BotAction>) -> Self {
        let mut state = ListState::default();
        state.select(Some(0));
        Self {
            state,
            items: vec![
                ("Dumb Inspect Map", BotAction::DumbInspect),
                ("Tasks Dumb Crown", BotAction::TasksDumbCrown),
                ("Record", BotAction::Record),
                ("Update", BotAction::Update),
                ("Quit", BotAction::Quit),
            ],
            action_tx,
        }
    }

    pub fn next(&mut self) {
        let i = match self.state.selected() {
            Some(i) => {
                if i >= self.items.len() - 1 {
                    0
                } else {
                    i + 1
                }
            }
            None => 0,
        };
        self.state.select(Some(i));
    }

    pub fn previous(&mut self) {
        let i = match self.state.selected() {
            Some(i) => {
                if i == 0 {
                    self.items.len() - 1
                } else {
                    i - 1
                }
            }
            None => 0,
        };
        self.state.select(Some(i));
    }
}

pub fn run_tui(action_tx: Sender<BotAction>) -> Result<(), Box<dyn Error>> {
    enable_raw_mode()?;
    let mut stdout = io::stdout();
    execute!(stdout, EnterAlternateScreen, EnableMouseCapture)?;
    let backend = CrosstermBackend::new(stdout);
    let mut terminal = Terminal::new(backend)?;

    let mut app = App::new(action_tx);

    let res = run_app(&mut terminal, &mut app);

    disable_raw_mode()?;
    execute!(
        terminal.backend_mut(),
        LeaveAlternateScreen,
        DisableMouseCapture
    )?;
    terminal.show_cursor()?;

    if let Err(err) = res {
        println!("{:?}", err);
    }

    Ok(())
}

fn run_app<B: Backend>(terminal: &mut Terminal<B>, app: &mut App) -> Result<(), Box<dyn Error>> where <B as Backend>::Error: 'static {
    loop {
        terminal.draw(|f| ui(f, app))?;

        if event::poll(std::time::Duration::from_millis(100))? {
            if let Event::Key(key) = event::read()? {
                match key.code {
                    KeyCode::Char('q') => {
                        let _ = app.action_tx.send(BotAction::Quit);
                        return Ok(());
                    }
                    KeyCode::Down | KeyCode::Char('j') => app.next(),
                    KeyCode::Up | KeyCode::Char('k') => app.previous(),
                    KeyCode::Enter => {
                        if let Some(i) = app.state.selected() {
                            let action = &app.items[i].1;
                            match action {
                                BotAction::Quit => {
                                    let _ = app.action_tx.send(BotAction::Quit);
                                    return Ok(());
                                }
                                BotAction::DumbInspect => { let _ = app.action_tx.send(BotAction::DumbInspect); }
                                BotAction::TasksDumbCrown => { let _ = app.action_tx.send(BotAction::TasksDumbCrown); }
                                BotAction::Record => { let _ = app.action_tx.send(BotAction::Record); }
                                BotAction::Update => { let _ = app.action_tx.send(BotAction::Update); }
                            }
                        }
                    }
                    _ => {}
                }
            }
        }
    }
}

fn ui(f: &mut ratatui::Frame, app: &mut App) {
    let chunks = Layout::default()
        .direction(Direction::Horizontal)
        .constraints([Constraint::Percentage(30), Constraint::Percentage(70)].as_ref())
        .split(f.area());

    let items: Vec<ListItem> = app
        .items
        .iter()
        .map(|i| ListItem::new(i.0))
        .collect();

    let list = List::new(items)
        .block(Block::default().title(" Actions (Up/Down, Enter) ").borders(Borders::ALL))
        .highlight_style(Style::default().fg(Color::Yellow).add_modifier(Modifier::BOLD))
        .highlight_symbol(">> ");

    f.render_stateful_widget(list, chunks[0], &mut app.state);

    let mut log_text = "Select an action from the left panel.\n\nThe bot runs seamlessly in the background.\nPress 'q' to quit.\n\n".to_string();
    if let Ok(logs) = crate::bot::PYTHON_LOGS.lock() {
        let max_lines = (chunks[1].height.saturating_sub(2)) as usize;
        let start = if logs.len() > max_lines { logs.len() - max_lines } else { 0 };
        for line in &logs[start..] {
            log_text.push_str(line);
            log_text.push('\n');
        }
    }

    let info = Paragraph::new(log_text)
        .block(Block::default().title(" Status / Logs ").borders(Borders::ALL))
        .style(Style::default().fg(Color::White))
        .wrap(ratatui::widgets::Wrap { trim: false });
    
    f.render_widget(info, chunks[1]);
}
