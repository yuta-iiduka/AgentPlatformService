console.log("_base.js is called.");
const head = document.querySelector(".head");
const body = document.querySelector(".body");
const foot = document.querySelector(".foot");
const endpoints = document.querySelector("meta[name=endpoints]").dataset;
const wsevents  = document.querySelector("meta[name=wsevents]").dataset;
const flash = document.querySelector(".flash");
const current_user       = document.querySelector("#current_user_id");
const current_user_id    = current_user?.dataset.current_user_id;
const current_user_name  = current_user?.dataset.current_user_name;
const current_user_email = current_user?.dataset.current_user_email;

// ハンバーガーメニューの初期化
document.addEventListener('DOMContentLoaded', () => {
    const burgers = document.querySelectorAll('.navbar-burger');
    burgers.forEach((burger) => {
        burger.addEventListener('click', () => {
            const target = document.getElementById(burger.dataset.target);
            burger.classList.toggle('is-active');
            target.classList.toggle('is-active');
        });
    });
});

/**
 * URLパラメータを取得もしくは、設定する関数
 * @param {String} key :パラメータキー
 * @param {String} val :パラメータ値
 */
function url_param(key,val=null){
    const params = new URLSearchParams(window.location.search);
    let result = null;
    if(val){
        const url = new URL(window.location.href);
        url.searchParams.set(key, val);
        history.pushState({}, "", url);
        result = url.toString();
    }else{
        result = params.get(key);
    }
    return result;
}

/**
 * エンドポイントからURLを解決する関数
 * @param {String} endpoint 
 * @returns
 */
function url_for(endpoint,option={}){
    let param = "";
    let param_list = [];
    const param_keys = Object.keys(option);
    if(param_keys.length > 0){
        param = "?";
    }
    for(let key of param_keys){
        param_list.push(`${key}=${option[key]}`);
    }
    param += param_list.join("&");
    return `${endpoints[endpoint]}${param}`;
}

/**
 * URLから画面遷移する関数
 * @param {String} url 
 */
function a(url){
    window.location.href = `${window.location.protocol}//${window.location.host}${url}`;
}

function ws_url_for(func){
    return wsevents[func];
}

/**
 * 通知モーダルを表示する 同期関数
 * @param {String} str          : 表示する文字列
 * @param {Function} callback   : 描画するための関数(指定しない場合、ブラウザのalert()もしくは、message()を呼び出す。)
 */
function show_message(str="",callback=null){
    let msg = ""
    if(str=="" && flash){
        console.log(flash.textContent);
        msg = flash.textContent;
    }else if(str != ""){
        console.log(str);
        msg = str
    }

    msg = msg.trim();
    if(msg != ""){
        if(callback){
            callback(msg);
        }else if(alert_modal){
            alert_modal.message(msg);
        }else{
            window.alert(msg);
        }        
    }
}

/**
 * 確認モーダルを表示する 非同期関数
 * @param {String} str          : 表示する文字列
 * @param {Function} callback   : 描画するための関数(指定しない場合、ブラウザのalert()もしくは、message()を呼び出す。)
 */
async function show_confirm(message, callback=null){
    let result = false;
    if(callback){
        result = await callback();
    }else if(confirm_modal){
        result = await confirm_modal.confirm(message);
    }else{
        result = window.confirm(message)
    }
    return result;
}

let htmxm  = null;
let socket = null;
let ws     = null;
document.addEventListener("DOMContentLoaded", ()=>{
    // ヘッダー・フッターの表示・非表示
    frame = url_param("frame");
    if(frame && JSON.parse(frame)==false){
        head.style.display = "none";
        foot.style.display = "none";
        body.style.height = "100%";
    }
    document.body.style.display = "block";

    // SocketIOの初期化
    socket = io(window.location.origin,{auth:{user_id:current_user_id}});
    ws = new WS(socket,current_user_id);

    // HTMXの初期化
    htmxm = new HTMXManager(htmx);
    htmxm.init_event();

    // メッセージがあれば表示
    setTimeout(()=>{show_message();},100);
});

