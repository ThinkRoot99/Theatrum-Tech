/* Alegerea zi/noapte, pusă înainte să se deseneze pagina (altfel ar clipi). */
try{var t=localStorage.getItem("theatrum-tema");if(t==="zi"||t==="noapte")document.documentElement.setAttribute("data-tema",t)}catch(e){}
