import * as ReactDom from "react-dom";
import * as React from "react";
import {Component} from "react";
import Backsplash from "./components/Backsplash";
import TopBar, {LINKS} from "./components/TopBar";
import ItemCard from "./components/ItemCard";
import CenterBox from "./components/CenterBox";

interface ShopProps {}
interface ShopState {}

const ITEMS = [{
	imgsrc: "img/dog.jpg",
	title: "Винтовка Мосина обр. 1891/30",
	price: "250₽/шт"
},{
	imgsrc: "img/calico.jpg",
	title: "Патроны 7.62×54 R",
	price: "15₽/100шт"
},{
	imgsrc: "img/ffc.jpg",
	title: "Пистолет-пулемет ППШ-41",
	price: "800₽/шт"
},{
	imgsrc: "img/giant_cockle.jpg",
	title: "Ручная граната Ф-1",
	price: "45₽/шт"
},{
	imgsrc: "img/harp.jpg",
	title: "Пулемет Максима обр. 1910",
	price: "1500₽/шт"
},{
	imgsrc: "img/horse.jpg",
	title: "Противотанковое ружье ПТРД",
	price: "900₽/шт"
},{
	imgsrc: "img/melon.jpg",
	title: "Минометы 82-мм БМ-37",
	price: "1200₽/шт"
},{
	imgsrc: "img/murex.jpg",
	title: "Патроны 7.62×25 ТТ",
	price: "20₽/100шт"
},{
	imgsrc: "img/flagshell.png",
	title: "Секретные документы",
	price: "1000₽/шт",
	isFlag: true
},{
	imgsrc: "img/olive.jpg",
	title: "Каска СШ-40",
	price: "85₽/шт"
},{
	imgsrc: "img/persiancerith.jpg",
	title: "Сапожный крем",
	price: "5₽/шт"
},{
	imgsrc: "img/sundial.jpg",
	title: "Полевой телефон ТАИ-43",
	price: "350₽/шт"
},{
	imgsrc: "img/venuscomb.jpg",
	title: "Снайперская винтовка СВТ-40",
	price: "1800₽/шт"
},{
	imgsrc: "img/wentletrap.jpg",
	title: "Противогаз ШМ-41",
	price: "120₽/шт"
}];

export default class Shop extends Component<ShopProps, ShopState> {
	constructor(props: ShopProps) {
		super(props);
		this.state = {};
	}

	public render() {
		return <>
			<Backsplash></Backsplash>
			<TopBar links={LINKS}></TopBar>
			<CenterBox title="Каталог боеприпасов" className="beeg-margin"></CenterBox>
			<div className="item-card-holder">{ITEMS.map(i=>(
				<ItemCard {...i} key={i.imgsrc}></ItemCard>
			))}</div>
		</>;
	}
}

ReactDom.render(<Shop></Shop>, document.getElementById("root"))
