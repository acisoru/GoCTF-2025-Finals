import * as React from "react";
import {Component} from "react";

const isLoggedIn = readCookie("token");
export const LINKS = [isLoggedIn ? "Выйти" : "Вход", "Магазин", "Оплата", "Поставщики", isLoggedIn ? "Пополнить" : null].filter(n=>n!==null);

interface TopBarProps {
	links: string[];
}
interface TopBarState {
	linksVisible: boolean;
}

export default class TopBar extends Component<TopBarProps, TopBarState> {
	constructor(props: TopBarProps) {
		super(props);
		this.state = {
			linksVisible: false
		};
		window.addEventListener("click", e=>{
			let target = e.target as HTMLElement;
			while (target) {
				if (target.classList.contains("hamburger")) {
					return;
				}
				target = target.parentElement;
			}
			this.setState({linksVisible: false});
		});
	}

	private toggleBurgies() {
		this.setState({linksVisible: !this.state.linksVisible});
	}

	public render() {
		return <div className="topbar">
			<a href="/" className="logo-container">
				<div className="title-text">Военторг 1943</div>
			</a>
			<div className={"hamburger" + (this.state.linksVisible ? " blue-burgies-yum" : "")}>
				<div className="burgie" onClick={this.toggleBurgies.bind(this)}>☰</div>
				<div className="nav-dropdown">
					{this.props.links.map(l=>{
						const urlMap: {[key: string]: string} = {
							"Выйти": "logout",
							"Вход": "login", 
							"Магазин": "shop",
							"Оплата": "about",
							"Поставщики": "credits",
							"Пополнить": "addfunds"
						};
						return (
							<a key={l} className="navlink" href={
								"/" + (urlMap[l] || l.toLowerCase().replace(/\s/g, ""))
							}>{l}</a>
						);
					})}
				</div>
			</div>
		</div>;
	}
}

function readCookie(name: string) {
	let cookies = {} as {[key: string]: string};
	document.cookie.split(';').map(cookie => { 
		return (cookie[0] === " " ? cookie.slice(1) : cookie).split('=')
	}).forEach(keyval => {
		cookies[keyval[0]] = keyval[1];
	});
	return cookies[name];
}