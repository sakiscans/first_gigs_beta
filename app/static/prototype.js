/**
 * @fileoverview : Blocks submission of wireframe form. 
 * TODO: Delete this file once forms are wired up!! 
 */
document.addEventListener('submit', (event) => {
    if (event.target.hasAttribute('data-prototype')){
        event.preventDefault();
    }
    }); 