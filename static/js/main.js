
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

const hero = document.getElementById("hero");
const title = document.getElementById("hero-title");
const description = document.getElementById("hero-description");
const dots = document.querySelectorAll(".hero-dots button");

let currentSlide = 0;
let timer;

function showSlide(index) {
    currentSlide = index;

    const slide = slides[currentSlide];

    hero.style.backgroundImage =
        `linear-gradient(90deg, #080810 0%, rgba(8,8,16,.75) 45%, rgba(8,8,16,.1) 100%), url("${slide.image}")`;

    title.textContent = slide.title;
    description.textContent = slide.description;

    dots.forEach((dot, i) => {
        dot.classList.toggle("active", i === currentSlide);
    });
}

function startAutoSlide() {
    clearInterval(timer);

    timer = setInterval(() => {
        showSlide((currentSlide + 1) % slides.length);
    }, 6000);
}

dots.forEach((dot, index) => {
    dot.addEventListener("click", () => {
        showSlide(index);
        startAutoSlide();
    });
});

showSlide(0);
startAutoSlide();
