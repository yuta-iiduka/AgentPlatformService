// SocketIOのをラッピングした自製ライブラリ

class WS {

    constructor(socketio, user_id){
        this.io = socketio;
        this.user_id = user_id;
        this.public_room_name  = "public"
        this.private_room_name = `private-${user_id}`;
        this.handler = {info:null,message:null,error:null};
        this.init();
    }

    on(event,callback){
        if(typeof(event) != "string" || event == "" || event == null || event == undefined){
            throw Error("登録するイベント名が不適です。");
        }
        if(this.is_callback(callback)){
            this.io.on(event,(data)=>{
                callback(data);
            });
        }else{
            throw Error("登録するのは関数でないといけません。");
        }
    }

    emit(event, data){
        this.io.emit(event, data);
    }

    public(event, data){
        this.emit(event, data, this.public_room_name);
    }

    private(event, data){
        this.emit(event, data, this.private_room_name);
    }

    init(){
        this.on("info",(data)=>{
            console.log(data);
            if(this.is_callback(this.info)){this.info(data)}
        });
        this.on("message",(data)=>{
            console.log(data);
            if(this.is_callback(this.message)){this.message(data)}
        });
        this.on("error",(data)=>{
            console.log(data);
            if(this.is_callback(this.error)){this.error(data)}
        });
    }

    is_callback(callback){
        if(typeof(callback) == "function"){
            return true;
        }else{
            return false;
        }
    }

    get info(){
        return this.handler.info;
    }

    set info(handler){
        this.handler.info = handler;
    }

    get message(){
        return this.handler.message;
    }

    set message(handler){
        this.handler.message = handler;
    }

    get error(){
        return this.handler.error;
    }

    set error(handler){
        this.handler.error = handler;
    }

}