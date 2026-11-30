// SocketIOのをラッピングした自製ライブラリ

class WS {

    constructor(socketio, user_id){
        this.io = socketio;
        this.user_id = user_id;
        this.public_room_name  = "public"
        this.private_room_name = `private-${user_id}`;
    }

    on(event,callback){
        if(typeof(event) != "string" || event == "" || event == null || event == undefined){
            throw Error("登録するイベント名が不適です。");
        }
        if(typeof(callback) == "function"){
            this.io.on(event,(data)=>{
                callback(data);
            });
        }else{
            throw Error("登録するのは関数でないといけません。");
        }
    }

    emit(uri, data, to){
        this.io.emit(uri, data, to);
    }

    public(uri, data){
        this.emit(uri, data, this.public_room_name)
    }

    private(uri, data){
        this.emit(uri, data, this.private_room_name);
    }

}