import * as React from "react";
import {Component} from "react";

interface AcctMgmtProps {}
interface AcctMgmtState {
	isLogin: boolean;
}

export default class AcctMgmt extends Component<AcctMgmtProps, AcctMgmtState> {
	constructor(props: AcctMgmtProps) {
		super(props);
		this.state = {
			isLogin: true
		};
	}

	private toggleRole() {
		this.setState({isLogin: !this.state.isLogin});
	}

	public render() {
		return <div className="acct-container">
			<form className="acct-box" method="POST" action={this.state.isLogin ? "/login" : "/signup"}>
				<div className="acct-title">{this.state.isLogin ? "Вход" : "Регистрация"}</div>
				{this.state.isLogin ? "" : <div className="input-box">
					<label htmlFor="telegram">Telegram Username</label>
					<input id="telegram" name="telegram" type="text" maxLength={120} placeholder="@username"></input>
				</div>}
				<div className="input-box">
					<label htmlFor="username">Имя пользователя</label>
					<input id="username" name="username" type="text" required maxLength={40}></input>
				</div>
				<div className="input-box">
					<label htmlFor="password">Пароль</label>
					<input id="password" type="password" name="password" required maxLength={40}></input>
				</div>
				<a tabIndex={3} className="change-login" onClick={this.toggleRole.bind(this)} role="link">{
					this.state.isLogin ? "Нет аккаунта? Создайте его!" : "Уже есть аккаунт?"
				}</a>
				<button type="submit">{this.state.isLogin ? "Войти" : "Войти"}</button>
			</form>
		</div>;
	}
}
