document.addEventListener("DOMContentLoaded", function () {
  var formularis = document.querySelectorAll(".formulari-eliminar");
  formularis.forEach(function (formulari) {
    formulari.addEventListener("submit", function (event) {
      var confirmar = window.confirm("Segur que vols eliminar aquest element? Aquesta acció no es pot desfer.");
      if (!confirmar) {
        event.preventDefault();
      }
    });
  });
});
