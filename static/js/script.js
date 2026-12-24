// StyleSphere Welcome Message
console.log("Welcome to StyleSphere!");

// Search Function
function searchProducts() {
    alert("Welcome to StyleSphere! Explore your favourite fashion.");
}
// Open product images in full size
document.addEventListener("DOMContentLoaded", function () {

    document.querySelectorAll(".product-card img").forEach(function (img) {

        img.style.cursor = "pointer";

        img.addEventListener("click", function () {
            window.open(img.src, "_blank");
        });

    });

});