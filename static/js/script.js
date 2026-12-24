// StyleSphere Welcome Message
console.log("Welcome to StyleSphere!");

// Search Function
function searchProducts() {
    alert("Welcome to StyleSphere! Explore your favourite fashion.");
}
// StyleSphere Product Image Preview

document.addEventListener("DOMContentLoaded", function () {

   const images = document.querySelectorAll(".card img");

    const popup = document.createElement("div");
    popup.id = "imagePreviewPopup";

    popup.innerHTML = `
        <span id="closeImagePreview">&times;</span>
        <img id="previewImage" src="" alt="Full Size Product">
    `;

    document.body.appendChild(popup);

    images.forEach(function (img) {

        img.style.cursor = "pointer";

        img.addEventListener("click", function () {
            document.getElementById("previewImage").src = img.src;
            popup.style.display = "flex";
        });

    });

    document.getElementById("closeImagePreview").onclick = function () {
        popup.style.display = "none";
    };

    popup.addEventListener("click", function (event) {
        if (event.target === popup) {
            popup.style.display = "none";
        }
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            popup.style.display = "none";
        }
    });

});