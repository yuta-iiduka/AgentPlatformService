console.log("index.js is called");

const settings = document.querySelector("div.settings");
const mcp_settings = document.createElement("table");
mcp_settings.id = "mcp_settings";
mcp_settings.classList.add("table");
settings.appendChild(mcp_settings);

const et = new EnumTable(`#${mcp_settings.id}`);

// const toggle = new Toggle();
// toggle.build();
// toggle.draw();

const rd = new RequestData();

document.addEventListener("DOMContentLoaded", async ()=>{
    const conf = await rd.fetchGET(url_for("settings.mcp_index"));
    console.log(conf);

    et.header = (head) => {
        console.log("head", head);
        const tr = document.querySelector("tr");
        const th1 = document.createElement("th");
        th1.textContent = "状態";
        tr.appendChild(th1);
        const th2 = document.createElement("th");
        th2.textContent = "操作";
        tr.appendChild(th2);
    }
    et.drawer = (frame) =>{
        console.log("item", frame);
        const td     = document.createElement("td");
        const _      = document.createElement("div");
        const status = document.createElement("td");
        const sync_status = () => {
            status.textContent = toggle.status ? "ON" : "OFF";
            status.classList.add("--toggle-color");
            status.classList.remove("on");
            status.classList.remove("off");
            status.classList.add(status.textContent.toLowerCase());
        }
        td.appendChild(_);
        const toggle = new Toggle(_);
        toggle.event.on = async ()=>{
            const result = await rd.fetchGET(url_for("settings.mcp_on").replace("<mcp_id>",frame.dataset.id));
            console.log("result",result);
            sync_status();
        }
        toggle.event.off = async ()=>{
            const result = await rd.fetchGET(url_for("settings.mcp_off").replace("<mcp_id>",frame.dataset.id));
            console.log("result",result);
            sync_status();
        }
        toggle.build();
        if(isNaN(frame.dataset.pid)){
            toggle.status = false;
        }else{
            toggle.status = true;
        }

        sync_status();
        toggle.draw();

        frame.appendChild(status);
        frame.appendChild(td);
    }
    et.footer = (foot) => {
        console.log("foot", foot);
    }

    console.log(conf.mcpServerList);
    et.keys(conf.keys);
    et.insert(conf.mcpServerList);
    et.draw();

});