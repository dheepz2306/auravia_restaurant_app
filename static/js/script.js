// ============================================================
// WHITE Multi Cuisine Restaurant — Global Frontend Behaviour
// ============================================================

document.addEventListener("DOMContentLoaded", function () {
  /* ---- Loader ---- */
  const loader = document.getElementById("site-loader");
  if (loader) {
    window.addEventListener("load", () => {
      setTimeout(() => loader.classList.add("loaded"), 350);
    });
    // fallback in case load already fired
    setTimeout(() => loader.classList.add("loaded"), 2500);
  }

  /* ---- Navbar scroll state ---- */
  const navbar = document.querySelector(".navbar-luxury");
  if (navbar) {
    const onScroll = () => {
      navbar.classList.toggle("scrolled", window.scrollY > 40);
    };
    window.addEventListener("scroll", onScroll);
    onScroll();
  }

  /* ---- Highlight active nav link ---- */
  document.querySelectorAll(".navbar-luxury .nav-link").forEach((link) => {
    if (link.getAttribute("href") === window.location.pathname) {
      link.classList.add("active");
    }
  });

  /* ---- Scroll reveal animations ---- */
  const revealEls = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && revealEls.length) {
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("in-view");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.15 }
    );
    revealEls.forEach((el) => io.observe(el));
  } else {
    revealEls.forEach((el) => el.classList.add("in-view"));
  }

  /* ---- Auto-dismiss flash alerts ---- */
  document.querySelectorAll(".alert-auto-dismiss").forEach((alert) => {
    setTimeout(() => {
      alert.classList.remove("show");
      setTimeout(() => alert.remove(), 400);
    }, 4500);
  });

  /* ---- Add to cart (AJAX) ---- */
  document.querySelectorAll(".add-to-cart-form").forEach((form) => {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      const btn = form.querySelector("button[type=submit]");
      const originalHtml = btn.innerHTML;
      btn.disabled = true;
      btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i>';

      fetch(form.action, {
        method: "POST",
        headers: { "X-Requested-With": "XMLHttpRequest" },
        body: new FormData(form),
      })
        .then((res) => {
          if (res.redirected) {
            window.location.href = res.url; // not logged in -> login page
            return null;
          }
          return res.json();
        })
        .then((data) => {
          if (!data) return;
          if (data.success) {
            btn.innerHTML = '<i class="fa-solid fa-check"></i>';
            const cartBadge = document.getElementById("cart-count-badge");
            if (cartBadge) {
              cartBadge.textContent = data.cart_count;
              cartBadge.classList.remove("d-none");
            }
            setTimeout(() => {
              btn.innerHTML = originalHtml;
              btn.disabled = false;
            }, 1200);
          }
        })
        .catch(() => {
          btn.innerHTML = originalHtml;
          btn.disabled = false;
        });
    });
  });

  /* ---- Quantity steppers on cart page ---- */
  document.querySelectorAll(".qty-stepper").forEach((stepper) => {
    const input = stepper.querySelector("input[type=number]");
    stepper.querySelectorAll("button").forEach((btn) => {
      btn.addEventListener("click", () => {
        let val = parseInt(input.value || "1", 10);
        val = btn.dataset.action === "inc" ? val + 1 : Math.max(1, val - 1);
        input.value = val;
      });
    });
  });

  /* ---- Bootstrap form validation styling ---- */
  document.querySelectorAll(".needs-validation").forEach((form) => {
    form.addEventListener(
      "submit",
      (event) => {
        if (!form.checkValidity()) {
          event.preventDefault();
          event.stopPropagation();
        }
        form.classList.add("was-validated");
      },
      false
    );
  });

  /* ---- Menu category filter smooth active state (client hint only) ---- */
  document.querySelectorAll(".cat-pill").forEach((pill) => {
    pill.addEventListener("click", function () {
      document.querySelectorAll(".cat-pill").forEach((p) => p.classList.remove("active"));
      this.classList.add("active");
    });
  });

  /* ---- Set minimum date for reservation date input to today ---- */
  const dateInput = document.getElementById("reservation-date");
  if (dateInput) {
    const today = new Date().toISOString().split("T")[0];
    dateInput.setAttribute("min", today);
  }
});
