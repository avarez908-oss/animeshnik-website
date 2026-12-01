
document.addEventListener("DOMContentLoaded", () => {
    console.log("ANIMESHNIK 2.0 ishga tushdi!");

    // Anime kartochkalariga animatsiya
    const cards = document.querySelectorAll(".anime-card");

    cards.forEach((card, index) => {
        card.style.opacity = "0";
        card.style.transform = "translateY(20px)";

        setTimeout(() => {
            card.style.transition = "all 0.5s ease";
            card.style.opacity = "1";
            card.style.transform = "translateY(0)";
        }, index * 150);
    });
});
