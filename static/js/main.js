
const slides = [
    {
        image: "/static/images/hero-1.jpg",
        title: "ANIMESHNIK",
        description: "Sevimli animelaringizni o‘zbek tilida kashf eting."
    },
    {
        image: "/static/images/hero-2.jpg",
        title: "YANGI ANIMELAR",
        description: "Eng so‘nggi anime yangiliklari va qismlarini kuzating."
    },
    {
        image: "/static/images/hero-3.jpg",
        title: "ANIME OLAMI",
        description: "Sevimli qahramonlaringiz bilan yangi sarguzashtlarga sho‘ng‘ing."
    }
];

const hero = document.querySelector("#hero");
const title = document.querySelector("#hero-title");
const description = document.querySelector("#hero-description");
const dots = document.querySelectorAll(".hero-dots button");

let currentSlide = 0;

function showSlide(index) {
    currentSlide = (index + slides.length) % slides.length;

    const slide = slides[currentSlide];

    hero.style.backgroundImage =
        `linear-gradient(90deg, #080810 0%, rgba(8,8,16,.75) 45%, rgba(8,8,16,.1) 100%), url("${slide.image}")`;

    title.textContent = slide.title;
    description.textContent = slide.description;

    dots.forEach((dot, i) => {
        dot.classList.toggle("active", i === currentSlide);
    });
}

dots.forEach((dot, index) => {
    dot.addEventListener("click", () => {
        showSlide(index);
    });
});

showSlide(0);

setInterval(() => {
    showSlide(currentSlide + 1);
}, 6000);

// Anime kartochkalari animatsiyasi
const cards = document.querySelectorAll(".anime-card");

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = "1";
            entry.target.style.transform = "translateY(0)";
            observer.unobserve(entry.target);
        }
    });
});

cards.forEach(card => {
    card.style.opacity = "0";
    card.style.transform = "translateY(25px)";
    card.style.transition = "opacity .6s, transform .6s";
    observer.observe(card);
});
