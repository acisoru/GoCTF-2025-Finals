import * as React from "react";
import {Component} from "react";

interface ItemCardProps {
	imgsrc: string;
	title: string;
	price: string;
	isFlag?: boolean;
}
interface ItemCardState {}

export default class ItemCard extends Component<ItemCardProps, ItemCardState> {
	constructor(props: ItemCardProps) {
		super(props);
		this.state = {};
	}
	private buyItem() {
		let itemName = encodeURIComponent(this.props.title.toLowerCase().split(" ").join("-"));
		if (this.props.isFlag) {
			window.location = "/buyflag?item=" + itemName as any;
		} else {
			window.location = "/buy?item=" + itemName as any;
		}
	}

	public render() {
		return <div className="item-card">
			<div className="item-card-title">{this.props.title}</div>
			<div className="item-card-bottom">
				<div className="item-price">{this.props.price}</div>
				<button role="link" className="buy-now" onClick={this.buyItem.bind(this)}>BUY</button>
			</div>
		</div>;
	}
}
