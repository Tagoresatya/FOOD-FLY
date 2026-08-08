// ===============================
// FoodFly Favorites
// ===============================

const favoriteButtons = document.querySelectorAll(".favorite-btn");

favoriteButtons.forEach(button => {

    button.addEventListener("click", function () {

        const restaurantId = this.dataset.id;

        // Prevent double clicks
        this.disabled = true;

        fetch(`/restaurants/favorite/${restaurantId}/`, {
            method: "GET",
            headers: {
                "X-Requested-With": "XMLHttpRequest"
            }
        })
        .then(response => response.json())
        .then(data => {

            // ===============================
            // Update Heart Icon
            // ===============================

            if (data.favorited) {

                this.innerHTML =
                    '<i class="fa-solid fa-heart"></i>';

            } else {

                this.innerHTML =
                    '<i class="fa-regular fa-heart"></i>';

            }


            // ===============================
            // My Favorites Page
            // ===============================

            const card =
                document.getElementById(`favorite-${restaurantId}`);

            if (!data.favorited && card) {

                card.style.transition = "0.3s ease";
                card.style.opacity = "0";
                card.style.transform = "scale(0.9)";

                setTimeout(() => {

                    card.remove();

                    const remainingCards =
                        document.querySelectorAll(".favorite-card");

                    // Last favorite removed
                    if (remainingCards.length === 0) {

                        const container =
                            document.getElementById("favorites-container");

                        if (container) {
                            container.style.display = "none";
                        }

                        const emptyState =
                            document.getElementById("empty-favorites");

                        if (emptyState) {

                            emptyState.style.display = "block";

                        } else {

                            // Fallback if empty state isn't in DOM
                            if (container) {

                                container.insertAdjacentHTML(
                                    "afterend",
                                    `
                                    <div id="empty-favorites"
                                         class="text-center py-5">

                                        <div class="mb-4">
                                            <i class="fa-regular fa-heart"
                                               style="font-size:80px;color:#ff6b6b;">
                                            </i>
                                        </div>

                                        <h2 class="fw-bold">
                                            No Favorites Yet
                                        </h2>

                                        <p class="text-muted mb-4">
                                            Save your favorite restaurants
                                            and they'll appear here.
                                        </p>

                                        <a href="/"
                                           class="btn btn-primary rounded-pill px-4">

                                            Explore Restaurants

                                        </a>

                                    </div>
                                    `
                                );

                            }

                        }

                    }

                }, 300);

            }

        })
        .catch(error => {

            console.error(
                "Favorite request failed:",
                error
            );

        })
        .finally(() => {

            this.disabled = false;

        });

    });

});