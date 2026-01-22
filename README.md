# Telegram Topic Forwarder Bot

A Telegram bot that forwards messages from specific topics in a source channel to corresponding topics in a destination channel.

## Features

- Forwards messages from topics in a source Telegram channel
- Maps source topics to destination topics by name
- Supports multiple message types:
  - Text messages
  - Photos and documents
  - Messages with web previews
- Topic filtering with banned topics list
- Debug mode to discover topic IDs

## Prerequisites

- Python 3.7+
- Telegram API credentials (API ID and API Hash)
- Telegram Bot Token
- Admin access to both source and destination channels

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd forward_from_topics_tg
```

2. Install required dependencies:
```bash
pip install telethon
```

3. Create a `config.py` file with your credentials:

```python
# Telegram API credentials
API_ID = 'your_api_id'
API_HASH = 'your_api_hash'
BOT_TOKEN = 'your_bot_token'

# Channel IDs
SOURCE_CHANNELS = -1001234567890  # Source channel ID
DESTINATION_CHANNEL_ID = -1001234567890  # Destination channel ID

# Topic mapping: source topic name -> destination topic ID
DESTINATION_TOPIC_IDS = {
    'Topic Name 1': 12345,
    'Topic Name 2': 67890,
    # Add more topic mappings as needed
}

```

## Configuration

### Getting Your API Credentials

1. Visit [my.telegram.org](https://my.telegram.org)
2. Log in with your phone number
3. Go to "API development tools"
4. Create a new application to get your `API_ID` and `API_HASH`

### Getting Your Bot Token

1. Message [@BotFather](https://t.me/BotFather) on Telegram
2. Create a new bot with `/newbot`
3. Copy the bot token

### Finding Channel and Topic IDs

Run the bot in check mode to discover topic IDs:

```bash
python main.py check_ids
```

This will print topic names and IDs as new messages arrive in the source channel.

## Usage

### Run the forwarder bot:

```bash
python main.py run
```

### Check topic IDs:

```bash
python main.py check_ids
```

## How It Works

1. The bot connects to Telegram using both a user client and a bot client
2. It listens for new messages in the configured source channel
3. When a message arrives in a topic:
   - Extracts the topic name and ID
   - Checks if the topic is in the mapping dictionary
   - Forwards the message to the corresponding destination topic
4. Supports various message types while preserving media and formatting

## File Structure

- `main.py` - Main application logic with message handlers
- `config.py` - Configuration file
- `*.session` - Telegram session files (auto-generated)

## Logging

The bot uses Python's logging module to output:
- Info messages about forwarded messages
- Error messages for debugging
- Channel and topic information
