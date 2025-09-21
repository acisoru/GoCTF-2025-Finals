import * as ReactDom from "react-dom";
import * as React from "react";
import {Component} from "react";
import Backsplash from "./components/Backsplash";
import TopBar, {LINKS} from "./components/TopBar";
import CenterBox from "./components/CenterBox";

interface CreditsProps {}
interface CreditsState {}

export default class Credits extends Component<CreditsProps, CreditsState> {
	constructor(props: CreditsProps) {
		super(props);
		this.state = {};
	}

	public render() {
		return <>
			<Backsplash></Backsplash>
			<TopBar links={LINKS}></TopBar>
			<CenterBox title="Наши поставщики вооружений" className="smaller-title">
				<div className="wiki-attribution">
					<strong>Тульский оружейный завод</strong> - основной поставщик винтовок Мосина и патронов. Проверенное качество с 1712 года.
				</div>
				<div className="wiki-attribution">
					<strong>Ижевский механический завод</strong> - производство пистолетов-пулеметов ППШ-41 и автоматического оружия.
				</div>
				<div className="wiki-attribution">
					<strong>Сталинградский тракторный завод</strong> - производство танковых пушек и противотанкового вооружения.
				</div>
				<div className="wiki-attribution">
					<strong>Завод №9 им. Калинина</strong> - специализация на минометах и артиллерийских снарядах.
				</div>
				<div className="wiki-attribution">
					<strong>Подольский механический завод</strong> - производство ручных гранат и взрывчатых веществ.
				</div>
				<div className="wiki-attribution">
					<strong>Коломенский паровозостроительный завод</strong> - тяжелое артиллерийское вооружение и бронетехника.
				</div>
				<div className="wiki-attribution">
					<strong>Ленинградский металлический завод</strong> - корабельная артиллерия и морские мины.
				</div>
				<div className="wiki-attribution">
					<strong>Харьковский паровозостроительный завод</strong> - танковые двигатели и броневая защита.
				</div>
				<div className="wiki-attribution">
					<strong>Уралмашзавод</strong> - самоходная артиллерия и тяжелые орудия для фронта.
				</div>
				<div className="wiki-attribution">
					<strong>Горьковский автомобильный завод</strong> - военные грузовики и бронеавтомобили для снабжения войск.
				</div>
				<div className="wiki-attribution">
					<em>Все поставки осуществляются в рамках государственного плана военного производства 1943 года.</em>
				</div>
			</CenterBox>
		</>;
	}
}

ReactDom.render(<Credits></Credits>, document.getElementById("root"))
/*

		
		*/