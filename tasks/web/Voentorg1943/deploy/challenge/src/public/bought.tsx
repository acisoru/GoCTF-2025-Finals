import * as ReactDom from "react-dom";
import * as React from "react";
import {Component} from "react";
import Backsplash from "./components/Backsplash";
import TopBar, {LINKS} from "./components/TopBar";
import CenterBox from "./components/CenterBox";

interface BoughtProps {}
interface BoughtState {}

export default class Bought extends Component<BoughtProps, BoughtState> {
	constructor(props: BoughtProps) {
		super(props);
		this.state = {};
	}

	public render() {
		return <>
			<Backsplash></Backsplash>
			<TopBar links={LINKS}></TopBar>
			<CenterBox title="Успешная покупка!">
				<div className="remaining-balance">
					Остаток на счете: <em>Infinity</em>
				</div>
			</CenterBox>
		</>;
	}
}

ReactDom.render(<Bought></Bought>, document.getElementById("root"))
