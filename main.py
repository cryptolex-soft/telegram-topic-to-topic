from telethon import TelegramClient, events
from telethon.tl.types import MessageMediaWebPage, MessageMediaPhoto, MessageMediaDocument, MessageActionTopicCreate
import logging
import sys
import asyncio
import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

api_id = int(config.API_ID)
api_hash = config.API_HASH

source_channel_id = config.SOURCE_CHANNELS
destination_channel_id = config.DESTINATION_CHANNEL_ID
bot_token = config.BOT_TOKEN

client = TelegramClient('session_name', api_id, api_hash)
bot_client = TelegramClient('bot_session', api_id, api_hash)

async def main():
    await client.start()
    await bot_client.start(bot_token=bot_token)
    logger.info("Client and Bot started")
    
    try:
        source_channel = await client.get_entity(source_channel_id)
        logger.info(f"Source channel: {source_channel.title} (ID: {source_channel_id})")
        
        destination_channel = await bot_client.get_entity(destination_channel_id)
        logger.info(f"Destination channel: {destination_channel.title} (ID: {destination_channel_id})")
        
        @client.on(events.NewMessage(chats=source_channel_id))
        async def message_handler(event):
            message = event.message
            
            topic_id = None
            
            if message.reply_to and message.reply_to.reply_to_top_id:
                topic_id = message.reply_to.reply_to_top_id
            elif message.reply_to and message.reply_to.reply_to_msg_id:
                topic_id = message.reply_to.reply_to_msg_id
            else:
                print("Not from topic, skipping\n")
                return
            
            try:
                topic_message = await client.get_messages(source_channel, ids=topic_id)
                topic_name = None
                
                if topic_message and hasattr(topic_message, 'action') and topic_message.action:
                    if isinstance(topic_message.action, MessageActionTopicCreate):
                        topic_name = topic_message.action.title
                    else:
                        topic_name = topic_message.message if topic_message.message else None
                else:
                    topic_name = topic_message.message if topic_message and topic_message.message else None
                
                if not topic_name:
                    print("Could not determine topic name\n")
                    return
                
                print(f"Topic: {topic_name}, ID: {topic_id}")
                logger.info(f"Message from topic: {topic_name} (ID: {topic_id})")
                
                # Check if topic is in our dictionary
                if topic_name not in config.DESTINATION_TOPIC_IDS:
                    print(f"Topic '{topic_name}' not in destination mapping, skipping\n")
                    logger.info(f"Topic '{topic_name}' not in destination mapping, skipping")
                    return
                
                destination_topic_id = config.DESTINATION_TOPIC_IDS[topic_name]
                print(f"Forwarding to destination topic ID: {destination_topic_id}\n")
                logger.info(f"Forwarding to destination topic ID: {destination_topic_id}")
                
                if isinstance(message.media, MessageMediaWebPage):
                    await bot_client.send_message(
                        destination_channel_id,
                        message.text or message.message or "",
                        reply_to=destination_topic_id,
                        link_preview=False
                    )
                    logger.info(f"Web preview message sent to topic {destination_topic_id}")
                    
                elif isinstance(message.media, (MessageMediaPhoto, MessageMediaDocument)):
                    await bot_client.send_file(
                        destination_channel_id,
                        message.media,
                        caption=message.text or message.message or "",
                        reply_to=destination_topic_id
                    )
                    logger.info(f"Media message sent to topic {destination_topic_id}")
                    
                elif message.text or message.message:
                    await bot_client.send_message(
                        destination_channel_id,
                        message.text or message.message,
                        reply_to=destination_topic_id,
                        link_preview=False
                    )
                    logger.info(f"Text message sent to topic {destination_topic_id}")
                    
                else:
                    logger.warning(f"Unknown message type")
                
            except Exception as e:
                logger.error(f"Error processing message: {e}")
                import traceback
                traceback.print_exc()
        
        logger.info("Bot is running. Listening for messages...")
        await client.run_until_disconnected()
        
    except Exception as e:
        logger.error(f"Error in main: {e}")
        raise

        
async def get_channel_ids():
    await client.start()
    
    try:
        channel = await client.get_entity(source_channel_id)
        logger.info(f"Channel: {channel.title} (ID: {source_channel_id})")
        
        @client.on(events.NewMessage(chats=source_channel_id))
        async def topic_handler(event):
            message = event.message
            
            if message.reply_to and message.reply_to.reply_to_top_id:
                topic_id = message.reply_to.reply_to_top_id
                if topic_id not in config.banned_topic_ids:
                    try:
                        topic_message = await client.get_messages(channel, ids=topic_id)
                        if topic_message and hasattr(topic_message, 'action') and topic_message.action:
                            if isinstance(topic_message.action, MessageActionTopicCreate):
                                topic_name = topic_message.action.title
                            else:
                                topic_name = topic_message.message if topic_message.message else "Unknown"
                        else:
                            topic_name = topic_message.message if topic_message and topic_message.message else "Unknown"
                        print(f"Topic: {topic_name}, ID: {topic_id}")
                    except Exception as e:
                        print(f"Topic ID: {topic_id} (error: {e})")
            elif message.reply_to and message.reply_to.reply_to_msg_id:
                topic_id = message.reply_to.reply_to_msg_id
                if topic_id not in config.banned_topic_ids:
                    try:
                        topic_message = await client.get_messages(channel, ids=topic_id)
                        if topic_message and hasattr(topic_message, 'action') and topic_message.action:
                            if isinstance(topic_message.action, MessageActionTopicCreate):
                                topic_name = topic_message.action.title
                            else:
                                topic_name = topic_message.message if topic_message.message else "Unknown"
                        else:
                            topic_name = topic_message.message if topic_message and topic_message.message else "Unknown"
                        print(f"Topic: {topic_name}, ID: {topic_id}")
                    except Exception as e:
                        print(f"Topic ID: {topic_id} (error: {e})")
        
        logger.info("Listening for messages in topics...")
        await client.run_until_disconnected()
        
    except Exception as e:
        logger.error(f"Error: {e}")

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python main.py [run|check_ids]")
        sys.exit(1)

    mode = sys.argv[1].lower()
    if mode == 'run':
        asyncio.run(main())
    elif mode == 'check_ids':
        asyncio.run(get_channel_ids())
    else:
        print(f"Unknown mode: {mode}")
        print("Usage: python main.py [run|check_ids]")