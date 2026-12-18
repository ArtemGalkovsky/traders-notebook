function generateChat(messagesElement) {
    const messagesElements = messagesElement.querySelectorAll("span")

    let chat = []

    messagesElements.forEach(messageElemenet => {
        const text = messageElemenet.innerText
        const role = messageElemenet.className

        chat.push({role: role === "bot" ? "assistant" : "user", content: text})
    });

    return chat
}

function sendPromt(sendButton, promtElement) {
    const messagesElement = document.querySelector(".messages")
    const promt = promtElement.value

    if (promt.length === 0 || blockChat) {
        return
    }

    blockChat = true
    sendButton.style.backgroundColor = "gray"
    
    const newUserMessageElement = document.createElement("span")
    newUserMessageElement.innerText = promt
    newUserMessageElement.classList.add("user")

    messagesElement.appendChild(newUserMessageElement)

    fetch("/ask", {
        method: "POST",
        body: JSON.stringify(generateChat(messagesElement)),
        headers: {
            'Accept': 'application/json, text/plain',
            'Content-Type': 'application/json'
        }
    }).then(response => {
        response.text().then(text => {
            const newBotMessageElement = document.createElement("span")
            newBotMessageElement.innerText = text
            newBotMessageElement.classList.add("bot")
    
            messagesElement.appendChild(newBotMessageElement)
        
                    
            messagesElement.scrollTop = messagesElement.scrollHeight
            promtElement.value = ""
            blockChat = false

            sendButton.style.backgroundColor = "#3f2aff"
        })
    })
}

var blockChat = false

window.addEventListener("DOMContentLoaded", e => {
    const sendButton = document.querySelector("#send")
    const promtElement = document.querySelector("#input")
   
    promtElement.addEventListener("keydown", e => {
        if (e.code === "Enter") {
            e.preventDefault()
            sendPromt(sendButton, promtElement)
        }
    })
    sendButton.addEventListener("click", e => {
        sendPromt(sendButton, promtElement)
    })
    
})