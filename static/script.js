document.addEventListener('DOMContentLoaded', () => {
    // Register ScrollTrigger
    gsap.registerPlugin(ScrollTrigger);

    // 1. Hero Content Animations
    const heroTl = gsap.timeline({ defaults: { ease: "power3.out", duration: 1.2 }});

    heroTl.from(".section-tag", { y: 20, opacity: 0, delay: 0.5 })
          .from(".hero-title", { y: 40, opacity: 0 }, "-=0.8")
          .from(".hero-subtitle", { y: 30, opacity: 0 }, "-=0.8")
          .from(".hero-section .btn", { y: 20, opacity: 0, stagger: 0.2 }, "-=0.8")
          .from(".hero-section .mt-5", { opacity: 0 }, "-=0.5");

    // 2. Hero Image & Floating Cards Animation
    gsap.from(".hero-image", {
        scale: 1.1,
        opacity: 0,
        duration: 1.5,
        ease: "power2.out"
    });

    // Floating animation for small cards
    gsap.to(".floating-card", {
        y: 20,
        duration: 2,
        repeat: -1,
        yoyo: true,
        ease: "sine.inOut",
        stagger: 0.5
    });

    // 3. Scroll Reveal for Sections
    const revealSections = document.querySelectorAll('.py-5, #services, #pets');

    revealSections.forEach(section => {
        gsap.from(section, {
            scrollTrigger: {
                trigger: section,
                start: "top 80%",
            },
            y: 50,
            opacity: 0,
            duration: 1,
            ease: "power2.out"
        });
    });

    // 4. Card Hover Animations (using GSAP for smoother effect)
    document.querySelectorAll('.modern-card, .pet-card').forEach(card => {
        card.addEventListener('mouseenter', () => {
            gsap.to(card, { y: -10, duration: 0.3, ease: "power2.out" });
        });
        card.addEventListener('mouseleave', () => {
            gsap.to(card, { y: 0, duration: 0.3, ease: "power2.out" });
        });
    });

    // 5. Navbar appearance change on scroll
    const navbar = document.querySelector('.navbar');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.style.padding = "0.8rem 0";
            navbar.classList.add('shadow-sm');
        } else {
            navbar.style.padding = "1.2rem 0";
            navbar.classList.remove('shadow-sm');
        }
    });

    // Smooth scroll for nav links
    document.querySelectorAll('a.nav-link').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            const href = this.getAttribute('href');
            if (href.includes('#')) {
                const targetId = href.split('#')[1];
                const targetElement = document.getElementById(targetId);
                if (targetElement) {
                    e.preventDefault();
                    window.scrollTo({
                        top: targetElement.offsetTop - 80,
                        behavior: 'smooth'
                    });
                }
            }
        });
    });
});
