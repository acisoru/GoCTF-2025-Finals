// Fake frontline motion + ticker to make it feel alive
(function() {
  const phrases = [
    "Штаб: перекодировка ключей...",
    "Радио: связь установлена на частоте 33.55 МГц",
    "Тыл: боеприпасы доставлены",
    "Сапёры: карта укрепрайонов обновлена",
    "Шифровальщики: таблицы Виженера заменены",
    "Артподготовка: рассчёт углов наведения...",
  ];
  const ticker = document.getElementById('ticker');
  let i = 0;
  setInterval(() => {
    ticker.textContent = phrases[i++ % phrases.length];
  }, 1600);
})();
