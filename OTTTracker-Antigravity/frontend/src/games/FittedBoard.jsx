import React, {cloneElement, useLayoutEffect, useRef, useState} from "react";

export function boardScale(available, natural) {
  return Math.min(1, Math.max(1, available) / natural);
}

// Keep the original coordinate system (including artwork and animation layers).
// The inner frame removes the *unscaled* layout footprint, not visible content.
export default function FittedBoard({children, natural = 780, enlarged = 1040, zoom = false}) {
  const ref = useRef(null), [width, setWidth] = useState(natural);
  useLayoutEffect(() => {
    const measure = () => {
      const next = ref.current?.clientWidth;
      if (next > 0) setWidth(next);
    };
    measure();
    const observer = typeof ResizeObserver === "undefined" ? null : new ResizeObserver(measure);
    if (observer) observer.observe(ref.current);
    window.addEventListener("resize", measure);
    return () => { observer?.disconnect(); window.removeEventListener("resize", measure); };
  }, []);
  const size = zoom ? enlarged : Math.max(natural, width);
  const scale = zoom ? 1 : boardScale(width, size);
  return <div ref={ref} className={`mp-board-scroll mp-fitted-scroll${zoom ? " is-enlarged" : ""}`}>
    <div className="mp-board-fit" style={{width: zoom ? size : "100%", height: size * scale}}>
      {cloneElement(children, {style: {...children.props.style, width: size, height: size, minWidth: 0, transform: `scale(${scale})`, transformOrigin: "top left"}})}
    </div>
  </div>;
}
