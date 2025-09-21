import "dotenv/config";
import * as express from "express";
import * as TelegramBot from "node-telegram-bot-api";

const app = express();
app.use(express.json());

const BOT_TOKEN = process.env.TELEGRAM_BOT_TOKEN;

if (!BOT_TOKEN) {
    console.error('[ERROR] TELEGRAM_BOT_TOKEN не найден в переменных окружения!');
    console.error('[ERROR] Добавьте TELEGRAM_BOT_TOKEN=your_bot_token в .env файл');
    process.exit(1);
}

let bot: TelegramBot;
try {
    bot = new TelegramBot(BOT_TOKEN, { polling: true });
    console.log('[BOT] Telegram бот успешно инициализирован');
} catch (error) {
    console.error('[ERROR] Ошибка инициализации Telegram бота:', error);
    process.exit(1);
}

const userMappings = new Map<string, number>();

const pendingCodes = new Map<string, string>();

app.post("/sendMessage", async (req, res) => {

	if (req?.body?.tag && req?.body?.message) {
		let success = await sendMessage(req.body.tag, req.body.message);
		res.end(success + "");
		return;
	}
	res.sendStatus(401);
});

app.post("/userExists", async (req, res) => {
	
	if (req?.body?.tag) {
		let success = true;
		res.end(success + "");
		return;
	}
	res.sendStatus(401);
});


bot.onText(/\/start/, (msg: TelegramBot.Message) => {
	handleStartCommand(msg);
});

bot.on('message', (msg: TelegramBot.Message) => {
	if (msg.text && !msg.text.startsWith('/')) {
		handleUsernameMessage(msg);
	} else {
	}
});

bot.on('error', (error: Error) => {
	console.error('[BOT ERROR]', error);
});

bot.on('polling_error', (error: Error) => {
	console.error('[POLLING ERROR]', error);
});

function handleStartCommand(msg: TelegramBot.Message) {
	const chatId = msg.chat.id;
	const telegramUsername = msg.from?.username;
	
	if (telegramUsername) {
		const lowerUsername = telegramUsername.toLowerCase();
		const pendingCode = pendingCodes.get(lowerUsername);
		
		if (pendingCode) {

			bot.sendMessage(chatId, `Ваш код двухфакторной аутентификации: \`${pendingCode}\``, { parse_mode: 'Markdown' })
				.then(() => {
				})
				.catch((error: Error) => {
					console.error(`[HANDLER] Ошибка отправки кода пользователю ${telegramUsername}:`, error);
				});
			pendingCodes.delete(lowerUsername);
			userMappings.set(lowerUsername, chatId);
			userMappings.set(telegramUsername, chatId);
		} else {
			bot.sendMessage(chatId, 
				`Добро пожаловать! Запросите код 2FA на сайте.`
			);
			userMappings.set(lowerUsername, chatId);
			userMappings.set(telegramUsername, chatId);
		}
	} else {
		bot.sendMessage(chatId, `Ошибка: У вас не установлен Telegram username. Пожалуйста, установите username в настройках Telegram.`);
	}
}

function handleUsernameMessage(msg: TelegramBot.Message) {
	const chatId = msg.chat.id;
	const telegramUsername = msg.from?.username;
	const messageText = msg.text?.trim() || '';
	

	const lowerMessageText = messageText.toLowerCase();
	const pendingCode = pendingCodes.get(lowerMessageText);
	
	if (pendingCode) {
		bot.sendMessage(chatId, `Ваш код двухфакторной аутентификации: \`${pendingCode}\``, { parse_mode: 'Markdown' })
			.then(() => {
			})
			.catch((error: Error) => {
			});
		pendingCodes.delete(lowerMessageText);
		
		if (telegramUsername) {
			userMappings.set(telegramUsername.toLowerCase(), chatId);
			userMappings.set(telegramUsername, chatId);
		}
		userMappings.set(lowerMessageText, chatId);
		userMappings.set(messageText, chatId);
		
	} else {
	}
}

async function sendMessage(usertag: string, message: string): Promise<boolean> {
	
	try {
		const codeMatch = message.match(/`([0-9a-fA-F]{6})`/);
		
		if (codeMatch) {
			const code = codeMatch[1];
			const cleanTag = usertag.replace('@', '').toLowerCase();

			pendingCodes.set(cleanTag, code);

			const chatId = userMappings.get(cleanTag);
			
			if (chatId) {
				try {
					await bot.sendMessage(chatId, `Ваш код двухфакторной аутентификации: \`${code}\``, { parse_mode: 'Markdown' });
					pendingCodes.delete(cleanTag);
				} catch (error: any) {
				}
			} else {
			}
			
			return true;
		}
		
		return false;
	} catch (error) {
		return false;
	}
}

process.on('unhandledRejection', function(err, promise) {
    console.error('THIS IS FINE (promise: ', promise, ', reason: ', err, ').');
});

// Start Express server
const port = process.env.BOT_PORT || 3345;
console.log(`[STARTUP] Запуск Express сервера на порту ${port}...`);
app.listen(port, () => {
	console.log(`[STARTUP] Сервер запущен на порту ${port}`);
	console.log(`[STARTUP] Telegram бот активен и ожидает сообщений!`);
});