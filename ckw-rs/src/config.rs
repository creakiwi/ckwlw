use serde::{Deserialize, Serialize};

#[derive(Debug, Deserialize, Serialize)]
pub struct SequenceConfig {
    pub sequence: Vec<ActionStep>,
}

#[derive(Debug, Deserialize, Serialize)]
pub struct ActionStep {
    pub action: String,
    pub value: String,
}
