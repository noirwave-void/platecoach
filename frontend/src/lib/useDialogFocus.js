import { useEffect, useRef } from "react";

export function useDialogFocus(onClose) {
  const element=useRef(null),close=useRef(onClose);close.current=onClose;
  useEffect(()=>{
    const previous=document.activeElement,overflow=document.body.style.overflow;
    document.body.style.overflow="hidden";
    const dialog=element.current;
    if(!dialog?.contains(document.activeElement))dialog?.querySelector('input, select, button')?.focus();
    function keydown(event){
      if(event.key==="Escape"){event.preventDefault();close.current();}
      if(event.key!=="Tab")return;
      const items=[...(dialog?.querySelectorAll('button:not([disabled]),input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex="0"]')||[])].filter(item=>item.getClientRects().length);
      if(!items.length)return;
      const first=items[0],last=items.at(-1);
      if(event.shiftKey&&(document.activeElement===first||!dialog.contains(document.activeElement))){event.preventDefault();last.focus();}
      else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first.focus();}
    }
    document.addEventListener('keydown',keydown);
    return()=>{document.removeEventListener('keydown',keydown);document.body.style.overflow=overflow;if(previous?.isConnected)previous.focus();};
  },[]);
  return element;
}
