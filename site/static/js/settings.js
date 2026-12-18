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
    const currentPasswordElement = document.querySelector("#current_password")
    const newPasswordElement = document.querySelector("#new_password")

    const changePasswordButton = document.querySelector("#change_password")

    changePasswordButton.addEventListener("click", e => {
        const oldPassword = currentPasswordElement.value
        const newPassword = newPasswordElement.value

        currentPasswordElement.addEventListener("input", e => {
            changePasswordButton.textContent = "Change Password"
        })

        newPasswordElement.addEventListener("input", e => {
            changePasswordButton.textContent = "Change Password"
        })

        sha256(oldPassword).then(oldHash => {
            const oldPasswordHash = oldHash
            
            sha256(newPassword).then(newHash => {
                const newPasswordHash = newHash

                fetch("/change_password", {
                    method: "POST",
                    body: `{"old": "${oldPasswordHash}", "new": "${newPasswordHash}"}`,
                    headers: {
                        'Accept': 'application/json, text/plain',
                        'Content-Type': 'application/json'
                    }
                }).then(response => {
                    if (response.status != 200) {
                        changePasswordButton.textContent = "Error"
                    } else {
                        window.location.replace("/log_out")
                    }
                })
            })
        })
    })

    const apiKeyElement = document.querySelector("#api")
    const secretKeyElement = document.querySelector("#secret")
    const saveButton = document.querySelector("#save")
    
    apiKeyElement.addEventListener("input", e => {
        saveButton.textContent = "Save secrets"
    })

    secretKeyElement.addEventListener("input", e => {
        saveButton.textContent = "Save secrets"
    })

    saveButton.addEventListener("click", e => {
        const api = apiKeyElement.value
        const secret = secretKeyElement.value

        fetch("/change_secrets", {
            method: "POST",
            body: `{"api": "${api}", "secret": "${secret}"}`,
            headers: {
                'Accept': 'application/json, text/plain',
                'Content-Type': 'application/json'
            }
        }).then(response => {
            if (response.status != 200) {
                saveButton.textContent = "Error"
            } else {
                saveButton.textContent = "Done."
            }
        })
    })
})