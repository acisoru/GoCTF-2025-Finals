import * as express from "express";
import {Request, Response} from "express";
import * as path from "path";
import * as fs from "fs";
import * as cookie from "cookie-parser";
import rateLimit from "express-rate-limit";
import Database from "./Database";
import { dmUser, checkUserExists } from "./comms";
import CodeGen from "./Code";
import { DATABASE_URL, FLAG, WEBSITES } from "./Config";

const app = express();
const template = fs.readFileSync(path.join(__dirname, "public/template.html")).toString();

const PORT = 1337;
const db = new Database(DATABASE_URL);
const mfa = new CodeGen(3);
const tokenGranter = new CodeGen(64);

const ratelimit = rateLimit({
	windowMs: 15 * 60 * 1000,
	max: 100,
	standardHeaders: true,
});

app.use(express.static(path.join(__dirname, "public")));

app.use(cookie());

app.use((req, res, next)=>{
	if (!req.cookies) {
		req.cookies = {}
	}
	next();
});
app.use(async (req, res, next) => {
	if (req.cookies?.token) {
		if ((req.path === "/2fa" ? false : !(await db.getAccountFromToken(req.cookies.token))) || 
			(req.path === "/2fa" ? !tokenGranter.isCodeValid(req.cookies.token) : false)) {
			res.clearCookie("token");
			delete req.cookies.token;
		}
	}
	next();
});


app.use("/2fa", ratelimit);
app.use("/signup", ratelimit);

app.use(express.json({limit: "10kb"}));
app.use(express.urlencoded({extended: true, limit: "10kb"}));

app.get("/", (req: Request, res: Response) => {
	respond(res, "index");
});

app.get("/2fa", (req, res) => {
	if (req?.cookies?.token) {
		if (tokenGranter.isCodeValid(req.cookies.token)) {
			respond(res, "twofa");
		} else {
			res.sendStatus(400);
		}
		return;
	}
	res.status(500);
	res.send("Missing Token");
});

app.post("/2fa", async (req, res) => {
	if (typeof req.cookies?.token === "string" && typeof req?.body?.code === "string") {
		
		// Уязвимость
		if (mfa.isCodeValid(req.body.code)) {
			mfa.consumeToken(req.body.code);
			if (tokenGranter.isCodeValid(req.cookies.token)) {
				let username = tokenGranter.consumeToken(req.cookies.token);
				await db.addAccountToken(username, req.cookies.token);
				res.redirect("/");
				return;
			} else {
				res.status(400);
				res.send("Invalid Token");
			}
		} else {
			res.status(400);
			res.send("Invalid 2FA code!");
			return;
		}
	} else {
	}
	res.sendStatus(400);
});
app.get("/buyflag", async (req, res) => {
	if (typeof req.cookies?.token === "string") {
		let username = await db.getAccountFromToken(req.cookies.token);
		if (username === "admin") {
			res.contentType("html");
			res.send(`<html><head><title>Receipt</title><link rel="stylesheet" type="text/css" href="css/fonts.css" media="screen"></head><body><h1 style="font-family: 'Solway'; font-size: 4em;">${FLAG}</h1></body></html>`);
		} else {
			res.redirect("/buy");
		}
	} else {
		res.redirect("/buy");
	}
});
app.get("/buy", async (req, res) => {
	if (req.cookies?.token) {
		let username = await db.getAccountFromToken(req.cookies.token);
		if (username === "admin") {
			respond(res, "bought")
		} else {
			respond(res, "buy");
		}
	} else {
		res.status(401);
		res.send("You must have an account to buy from us!");
	}
})
app.get("/logout", (req, res) => {
	res.clearCookie("token");
	res.redirect("/");
});
app.get("/addfunds", (req, res) => {
	if (req.cookies?.token) {
		respond(res, "addfunds");
	} else {
		res.sendStatus(401);
	}
})

app.post("/signup", async (req, res) => {
	if (isValidBody(req.body)) {
        let telegramUserExists = checkUserExists(req.body.telegram);
        if (!telegramUserExists) {
            res.status(500);
            res.send(`The user ${req.body.telegram} can't be contacted! Are you registered with the Telegram bot?`);
            return;
        }
		let hasUser = await db.hasUser(req.body.username);
		if (!hasUser) {
			let messageSuccess = await dmUser(req.body.telegram, `Your two-factor authentication code is: \`${mfa.genCode().value}\``);
			if (messageSuccess) {
                let userSuccess = await db.createUser(req.body.username, req.body.password, req.body.telegram);
				if (userSuccess) {
					res.cookie("token", tokenGranter.genCode(req.body.username).value);
					res.redirect("/2fa");
				} else {
					res.status(400);
					res.send(`Can't create user!`);
				}
			} else {
				res.status(500);
				res.send(`Cannot send ${req.body.telegram} a message! Is your Telegram username correct and have you started the bot?`);
			}
		} else {
			res.status(400);
			res.send(`A user with name ${req.body.username} already exists!`);
		}
	} else {
		res.status(400);
		res.send("Malformed Request Body");
	}
});

app.post("/login", async (req, res) => {
	if (typeof req?.body?.username === "string" && req?.body?.password) {
		if (!req.body?.password?.length) {
			res.status(404);
			res.send("Malformed string. Invalid length!");
			return;
		} else {
			if (typeof req.body.password !== "string") {
				delete req.body.password.length;
			}
		}
		let account = await db.checkLogin(req.body.username, req.body.password);
		if (account) {
			if (account.telegram === "none") {
				res.cookie("token", tokenGranter.genCode(req.body.username).value);
				res.redirect("/2fa");
			} else {
				let messageSuccess = await dmUser(account.telegram, `Your two-factor authentication code is: \`${mfa.genCode().value}\``);
				if (messageSuccess) {
					res.cookie("token", tokenGranter.genCode(req.body.username).value);
					res.redirect("/2fa");
				} else {
					res.status(500);
					res.send(`Cannot send ${account.telegram} a message! Is your Telegram username correct? Please make sure you have started a conversation with the bot first.`);
				}
			}
		} else {
			res.status(401);
			res.send(`Invalid Username or Password!`);
		}
	}
});

app.get("/bought", (req, res) => {
	res.send(":)");
})

app.get("/:siteName", (req: Request, res: Response) => {
	let site = WEBSITES.find(e => e.sitename === req.params.siteName);
	if (site?.sitename) {
		respond(res, site.sitename);
	} else {
		res.sendStatus(404);
	}
});

function isValidBody(body: any) {
	if (typeof body?.username === "string" &&
			typeof body?.password === "string" && 
			typeof body?.telegram === "string") {
		if (body.telegram.length <= 120 &&
				body.password.length <= 40 &&
				body.username.length <= 40) {
			if (body.telegram.match(/^@?[a-zA-Z0-9_]{5,32}$/) !== null) {
				return true;
			}
		}
	}
	return false;
}

function respond(res: any, filename: string) {
	res.set({
		"Content-Type": "text/html"
	});
	res.send(generatePage(filename));
}

function generatePage(name: string): string {
	let site = WEBSITES.find(e=>e.sitename===name);
	let html = template;
	for (let key of Object.keys(site)) {
		html = html.replace(new RegExp("\\$" + key.toUpperCase()), site[key]);
	}
	return html;
}

process.on('unhandledRejection', function(err, promise) {
    console.error('THIS IS FINE (promise: ', promise, ', reason: ', err, ').');
});

app.listen(PORT, "0.0.0.0");