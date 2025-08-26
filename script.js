// Utility: show flash messages
function showMessage(message, type = "info") {
    const msgBox = document.createElement("div");
    msgBox.textContent = message;
    msgBox.className = `alert ${type}`;
    msgBox.style.cssText = `
        position: fixed;
        top: 10px; right: 10px;
        background: ${type === "success" ? "#4caf50" : "#f44336"};
        color: white; padding: 10px 15px;
        border-radius: 6px;
        z-index: 9999;
    `;
    document.body.appendChild(msgBox);
    setTimeout(() => msgBox.remove(), 3000);
}

// Example: intercept add-to-cart links
document.addEventListener("DOMContentLoaded", () => {
    const addButtons = document.querySelectorAll(".add-to-cart");

    addButtons.forEach(btn => {
        btn.addEventListener("click", (event) => {
            // let Django handle normally if it's a <a>
            // but also show quick feedback
            showMessage("Item added to cart!", "success");
        });
    });

    // Example: handle checkout button
    const checkoutBtn = document.querySelector("#checkout-btn");
    if (checkoutBtn) {
        checkoutBtn.addEventListener("click", () => {
            showMessage("Processing order...", "info");
        });
    }
});