const favoriteButtons = document.querySelectorAll(".favorite-btn");

if (favoriteButtons.length > 0) {

    favoriteButtons.forEach(button => {

        button.addEventListener("click", function () {

            const restaurantId = this.dataset.id;

            fetch(`/restaurants/favorite/${restaurantId}/`, {
                method: "GET",
                headers: {
                    "X-Requested-With": "XMLHttpRequest"
                }
            })
            .then(response => response.json())
            .then(data => {

                if (data.favorited) {
                    this.innerHTML = '<i class="fa-solid fa-heart"></i>';
                } else {
                    this.innerHTML = '<i class="fa-regular fa-heart"></i>';
                }

                const card = document.getElementById(`favorite-${restaurantId}`);

if (!data.favorited && card) {

    card.style.transition = "0.3s";
    card.style.opacity = "0";
    card.style.transform = "scale(0.9)";

    setTimeout(() => {

    card.remove();

    const remainingCards =
        document.querySelectorAll(".favorite-card");

    if (remainingCards.length === 0) {

        document.getElementById("empty-favorites")
            .style.display = "block";

    }

}, 300);

}

            })
            .catch(error => {
                console.error(error);
            });

        });

    });

}