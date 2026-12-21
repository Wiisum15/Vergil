



const form = document.querySelector(".input-bar");
const textarea = document.querySelector(".input-bar textarea");
form.addEventListener("submit",send);

textarea.addEventListener("keydown", (event) => {

    if (event.key === "Enter") {
        if (!event.shiftKey) {
            event.preventDefault();
            form.requestSubmit();
        }
    }
});

const sendIcon = document.querySelector(".input-bar button img");

const sendButton = document.querySelector(".input-bar button");
async function send(event) {
    event.preventDefault();

    const chat = document.querySelector(".chat");
    const message = textarea.value.trim();

    

    if (!message){
        return;
    }
    
    textarea.value = "";

    const bubble = document.createElement("div");
    bubble.className = "message user";

    const text = document.createElement("p");
    text.textContent = message;
    bubble.append(message);

    chat.append(bubble);

    chat.scrollTop = chat.scrollHeight;

    const buffer = document.createElement("div");
    buffer.className = "message-row status-row";

    const imgs = document.createElement("div");
    imgs.className = "load_icon";

    const load_star = document.createElement("img");
    load_star.src = "assets/loader_star.png";
    load_star.className = "load-star";

    const load_wing = document.createElement("img");
    load_wing.src = "assets/loading_wing.png";
    load_wing.className = "load-wings";

    imgs.append(load_wing, load_star);

    const status = document.createElement("p");
    status.className = "status";
    status.textContent = "Inquiring";

    buffer.append(imgs, status);
    chat.append(buffer);

    sendIcon.src = "assets/idle_send.svg";

    chat.scrollTop = chat.scrollHeight;

    textarea.disabled = true;
    sendButton.disabled = true;
    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json"},
            body: JSON.stringify({message: message})
        });
        if (!res.ok) throw new Error(`Server error ${res.status}`);
        const data = await res.json();
        addVergilMessage(data.reply, data.sources);
    } catch (error) {
        addVergilMessage("Could not receive reply. Please check your connection or try again later.");
    } finally {
        buffer.remove();
        sendIcon.src = "assets/send.svg";
        sendButton.disabled = false;
        textarea.disabled = false;
        textarea.focus();
    }
}

function addVergilMessage(text, sources=[]) {

    const chat = document.querySelector(".chat");

    const bubble = document.createElement("div");

    const avatar = document.createElement("img");

    const reply = document.createElement("div");

    avatar.className = "avatar";
    avatar.src = "assets/logo_circle.svg";
    avatar.alt = "Vergil Avatar";


    bubble.className = "message vergil";

    reply.className = "reply";
    reply.innerHTML = DOMPurify.sanitize(marked.parse(text));

    bubble.append(reply);


    const message = document.createElement("div");

    const citations = document.createElement("div");
    citations.className = "sources";

    if (sources.length > 0) {
        sources.forEach((url,i) => {
            const doc = document.createElement("a");

            const host = new URL(url);
            if (host.protocol === "http:" || host.protocol === "https:") {
                doc.href = url;
            }
            doc.textContent = `${i+1} · ${host.hostname.replace("www.", "")}`;
            doc.target = "_blank";
            doc.rel = "noopener";

            citations.append(doc);
        });
        bubble.append(citations);
    }

    message.className = "message-row";


    message.append(avatar, bubble);

    chat.append(message);


    chat.scrollTop = chat.scrollHeight;


}