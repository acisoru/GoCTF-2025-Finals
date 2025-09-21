import * as ReactDom from "react-dom";
import * as React from "react";
import {Component} from "react";
import Backsplash from "./components/Backsplash";
import TopBar, {LINKS} from "./components/TopBar";
import CenterBox from "./components/CenterBox";

interface AboutProps {}
interface AboutState {}

export default class About extends Component<AboutProps, AboutState> {
	constructor(props: AboutProps) {
		super(props);
		this.state = {};
	}

	public render() {
		return <>
			<Backsplash></Backsplash>
			<TopBar links={LINKS}></TopBar>
			<CenterBox title="Система оплаты" className="smaller-title">
				<div>
					Военторг принимает оплату исключительно в советских рублях. Все поставки осуществляются через государственную систему снабжения. Заказы свыше 1000₽ получают скидку 10% и приоритетную доставку на передовую. За Родину!
				</div>
			</CenterBox>
		</>;
	}
}

ReactDom.render(<About></About>, document.getElementById("root"))
