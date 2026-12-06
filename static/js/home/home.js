const whatday = new WhatDay();
const hamburger_button = document.querySelector("#hamburger-button");
const hamburger = document.querySelector(".hamburger");
hamburger_button.addEventListener("click",(e)=>{
    const status = hamburger_button.dataset.status;
    if(status =="close"){
        hamburger_button.dataset.status = "open";
    }else{
        hamburger_button.dataset.status = "close";
    }
    hamburger.dataset.status = hamburger_button.dataset.status;
});


const question = document.querySelector("#question");
const submit   = document.querySelector("#submit");
const chat     = document.querySelector("#chat-history");
const ch       = new ChatHistory("#chat-history");
const rd       = new RequestData();
question.placeholder = whatday.get_today_meanning_text();
rd.streamer    = (data)=>{
    ch.current_frame.innerHTML = ch.sanitize(data);
}
submit.addEventListener("click", async ()=>{
    const q = question.value;
    submit.classList.add("is-loading");
    console.log(q);
    ch.append(ch.ROLE.USER, q);
    const target = ch.append(ch.ROLE.AGENT, "");
    ch.draw();
    question.value = "";
    const response = await rd.fetchPOST(submit.dataset.url,{id:submit.dataset.id,messages:ch.messages});
    target.content = response;
    submit.classList.remove("is-loading");
});


document.addEventListener("DOMContentLoaded",()=>{
    ws.info = (data)=>{
        if(data?.current_chat_id){
            console.log("current_stream",data);
            submit.dataset.id = data.current_chat_id;
        }
    }
});
