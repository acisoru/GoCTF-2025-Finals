export const TELEGRAM_ENDPOINT = "http://localhost:3345/";
export const DATABASE_URL = "mongodb://localhost:27017/users";

interface Website {
	[key: string]: string;
	sitename: string;
	title: string;
	description: string;
	jsfile: string;
	cssfile: string;
	themecolor: string;
}

export const WEBSITES = [{
	sitename: "index",
	title: "Военторг 1943",
	description: "Боеприпасы и снаряжение для фронта",
	jsfile: "js/index.js",
	cssfile: "css/styles.css",
	themecolor: "#2F4F2F"
},{
	sitename: "shop",
	title: "Арсенал Победы",
	description: "Качественные боеприпасы для наших войск",
	jsfile: "js/shop.js",
	cssfile: "css/styles.css",
	themecolor: "#2F4F2F"
},{
	sitename: "login",
	title: "Авторизация",
	description: "Вход в систему военного снабжения",
	jsfile: "js/login.js",
	cssfile: "css/styles.css",
	themecolor: "#2F4F2F"
},{
	sitename: "about",
	title: "Способы оплаты",
	description: "Финансирование военных поставок",
	jsfile: "js/about.js",
	cssfile: "css/styles.css",
	themecolor: "#2F4F2F"
},{
	sitename: "credits",
	title: "Поставщики",
	description: "Наши партнеры по военным поставкам",
	jsfile: "js/credits.js",
	cssfile: "css/styles.css",
	themecolor: "#2F4F2F"
},{
	sitename: "twofa",
	title: "Двухфакторная проверка",
	description: "Дополнительная защита военных данных",
	jsfile: "js/twofa.js",
	cssfile: "css/styles.css",
	themecolor: "#2F4F2F"
},{
	sitename: "addfunds",
	title: "Пополнение счета",
	description: "Финансирование военных закупок",
	jsfile: "js/addfunds.js",
	cssfile: "css/styles.css",
	themecolor: "#2F4F2F"
},{
	sitename: "buy",
	title: "Недостаточно средств",
	description: "Требуется дополнительное финансирование",
	jsfile: "js/buy.js",
	cssfile: "css/styles.css",
	themecolor: "#2F4F2F"
},{
	sitename: "bought",
	title: "Заказ оформлен!",
	description: "Боеприпасы будут доставлены на фронт",
	jsfile: "js/bought.js",
	cssfile: "css/styles.css",
	themecolor: "#2F4F2F"
}] as Website[];

export const FLAG = "GOCTF{Th3r3_w45_2FA_1n_1943_H0ly}";