// =========================
// Live Restaurant Search
// =========================

const searchInput = document.getElementById("restaurantSearch");

if (searchInput) {

    searchInput.addEventListener("keyup", function () {

        const value = this.value.toLowerCase();

        const cards = document.querySelectorAll(".restaurant-card");

        cards.forEach(card => {

            const restaurantName = card.dataset.name.toLowerCase();

            if (restaurantName.includes(value)) {

                card.style.display = "block";

            } else {

                card.style.display = "none";

            }

        });

    });

}