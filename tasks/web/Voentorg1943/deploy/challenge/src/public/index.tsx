import * as ReactDom from "react-dom";
import * as React from "react";
import Backsplash from "./components/Backsplash";
import TopBar, {LINKS} from "./components/TopBar";
import CenterBox from "./components/CenterBox";

interface MainProps {}
interface MainState {}

class Main extends React.Component<MainProps, MainState> {
	constructor(props: MainProps) {
		super(props);
		this.state = {};
	}
	public render() {
		return <>
			<Backsplash></Backsplash>
			<TopBar links={LINKS}></TopBar>
			<CenterBox title="Военторг 1943 - Арсенал Победы" className="big-top-margin"></CenterBox>
			<div className="action-dialogue">
				<div className="action-statement">
					<a href="/login">Зарегистрироваться </a>
					и получить доступ к военным поставкам
				</div>
				<div className="or-separator">Или</div>
				<div className="action-statement">
					<a href="/shop">Просмотреть каталог </a>
					боеприпасов и военного снаряжения
				</div>
			</div>
		</>;
	}
}

ReactDom.render(<Main></Main>, document.getElementById("root"));

export default {};