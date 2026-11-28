/* Peanut Wants to Know: site settings and small behaviours.
   ---------------------------------------------------------------
   SETTINGS: the only part that changes at launch.
   - Paste each Amazon link when the book goes live. Empty = "Coming soon".
   - Paste the form endpoints once MailerLite and Formspree are set up.
   --------------------------------------------------------------- */
const PWTK = {
  amazon: {
    b1: { au: "", us: "" },   // Colours on the Reef
    b2: { au: "", us: "" },   // Out on Poppy's Boat
    b3: { au: "", us: "" },   // The Rock Pool
    b4: { au: "", us: "" },   // The Daintree Rainforest
    b5: { au: "", us: "" },   // Outback Camping
    b6: { au: "", us: "" },   // The Flower Farm
    b7: { au: "", us: "" },   // Peanut at the Zoo
    b8: { au: "", us: "" },   // The Murray River
    b9: { au: "", us: "" },   // Rainy Day at Nanny and Poppy's
    b10: { au: "", us: "" },  // A Long Line of Love
  },
  // Amazon "write a review" links, same pattern as above
  review: { b1: "", b2: "", b3: "", b4: "", b5: "", b6: "", b7: "", b8: "", b9: "", b10: "" },
  signupEndpoint: "",   // MailerLite form action URL
  feedbackEndpoint: "", // Formspree form URL
};

/* Amazon buttons: <a data-book="b1" data-store="au"> */
document.querySelectorAll("[data-book][data-store]").forEach((a) => {
  const url = (PWTK.amazon[a.dataset.book] || {})[a.dataset.store];
  if (url) {
    a.href = url;
    a.removeAttribute("aria-disabled");
    a.rel = "noopener";
  } else {
    a.setAttribute("aria-disabled", "true");
    a.removeAttribute("href");
    const store = a.dataset.store === "au" ? "Amazon.com.au" : "Amazon.com";
    a.textContent = `Coming soon to ${store}`;
  }
});

document.querySelectorAll("[data-review]").forEach((a) => {
  const url = PWTK.review[a.dataset.review];
  if (url) { a.href = url; a.rel = "noopener"; }
  else { a.setAttribute("aria-disabled", "true"); a.removeAttribute("href"); a.textContent = "Reviews open when the book is live"; }
});

/* Forms post to the endpoint when one is set. Until then they say so plainly. */
function wireForm(form, endpoint, okText) {
  const msg = form.querySelector(".form-msg");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    if (!endpoint) {
      msg.textContent = "This form isn't connected yet. It goes live with the website launch.";
      return;
    }
    msg.textContent = "Sending...";
    try {
      const res = await fetch(endpoint, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } });
      if (!res.ok) throw new Error(res.status);
      form.reset();
      msg.textContent = okText;
    } catch (err) {
      msg.textContent = "Sorry, that didn't go through. Please try again, or email us instead.";
    }
  });
}
document.querySelectorAll("form.signup-form").forEach((f) =>
  wireForm(f, PWTK.signupEndpoint, "Thanks! Check your inbox to confirm, and your free printables will follow."));
document.querySelectorAll("form.feedback-form").forEach((f) =>
  wireForm(f, PWTK.feedbackEndpoint, "Thank you! Peanut's Dad reads every one."));

const y = document.getElementById("year");
if (y) y.textContent = new Date().getFullYear();
