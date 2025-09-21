import * as ReactDom from "react-dom";
import * as React from "react";
import {Component} from "react";
import Backsplash from "./components/Backsplash";
import TopBar, {LINKS} from "./components/TopBar";
import CenterBox from "./components/CenterBox";

interface BuyProps {}
interface BuyState {}

export default class Buy extends Component<BuyProps, BuyState> {
	constructor(props: BuyProps) {
		super(props);
		this.state = {};
	}

	public render() {
		return <>
			<Backsplash></Backsplash>
			<TopBar links={LINKS}></TopBar>
			<CenterBox title="Недостаточно средств"></CenterBox>
		</>;
	}
}

ReactDom.render(<Buy></Buy>, document.getElementById("root"))
