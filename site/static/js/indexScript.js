async function sha256(message) {
    // encode as UTF-8
    const msgBuffer = new TextEncoder().encode(message);

    // hash the message
    const hashBuffer = await crypto.subtle.digest('SHA-256', msgBuffer);

    // convert ArrayBuffer to Array
    const hashArray = Array.from(new Uint8Array(hashBuffer));

    // convert bytes to hex string                  
    const hashHex = hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
    return hashHex;
}

window.addEventListener("DOMContentLoaded", e => {
    const formSendButton = document.querySelector("form > button")

    formSendButton.addEventListener("click", e => {
        const loginElement = document.querySelector('.login')
        const passwordElement = document.querySelector('.password')
        const password = passwordElement.value

        loginElement.addEventListener("input", e => {
            formSendButton.textContent = "Sign in"
        })

        passwordElement.addEventListener("input", e => {
            formSendButton.textContent = "Sign in"
        })


        sha256(password).then(hash => {
            fetch("/check_user_credentials", {
                method: "POST",
                body: `{"passwordHash": "${hash ? hash : ""}", "login": "${loginElement.value ? loginElement.value : ""}"}`,
            }).then(response => {
                if (response.status != 200) {
                    formSendButton.textContent = "Error"
                } else {
                    window.location.replace("/notebook")
                }
            })
        })
    })
})