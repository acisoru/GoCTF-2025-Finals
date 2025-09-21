import * as mongoose from "mongoose";
import { DATABASE_URL } from "./Config";

const User = mongoose.model("User", new mongoose.Schema({
    username: String,
    password: String,
    telegram: String
}));

(async () => {
    await mongoose.connect("mongodb://localhost:27017");
    let admin = await User.findOne({username: "admin"}).exec();
    if (admin) {
        if (admin?.username === "admin" &&
                admin?.password === "3enIpzoJOGElDlB_Z" &&
                admin?.telegram === "none") {
            return;
        }
    }
    await (new User({
        username: "admin",
        password: "3enIpzoJOGElDlB_Z",
        telegram: "none"
    })).save();
})();