var isDrawing = false
var selectedTool = ""
var canvas, context;
var start_position

function getMousePosition(event) {
    return {
      x: event.offsetX,
      y: event.offsetY
    };
  }

function start_drawing(event) {
    console.log("START DRAWING, TOOL:", selectedTool)
    context.beginPath()
    start_position = getMousePosition(event)
    isDrawing = true
}

function render() {
    objects.forEach(object => {
        if (object.type === "Brush") {
            context.moveTo(object.start_position.x, object.start_position.y)
            context.lineTo(object.end_position.x, object.end_position.y)
            context.stroke()
        }
    })
}

function draw(event) {
    if (!isDrawing) return

    
    if (selectedTool == "Brush") {
        let current_position = getMousePosition(event)
        objects.push({
            type: selectedTool,
            start_position: start_position,
            end_position: current_position
        })
        clearCanvas()
        start_position = current_position
    }
}

function clearCanvas() {
    context.clearRect(0, 0, canvas.width, canvas.height)
}

function finish_drawing(event) {
    console.log("FINISH DRAWING, TOOL:", selectedTool)
    context.closePath()
    isDrawing = false
}

function prepareTools() {
    const brushToolButton = document.querySelector("#brush")
    brushToolButton.addEventListener("click", e => {
        selectedTool = selectedTool !== "Brush" ? "Brush" : ""
    })
}

window.addEventListener("DOMContentLoaded", e => {
    canvas = document.querySelector("#canvas")
    context = canvas.getContext("2d")

    canvas.width = canvas.offsetWidth
    canvas.height = canvas.offsetHeight
        
    context.strokeStyle = "#000000"
    context.lineJoin = "round"
    context.lineCap = "round"
    context.lineWidth = 100;

    prepareTools()

    canvas.addEventListener("mousedown", start_drawing)
    canvas.addEventListener("mousemove", draw)
    canvas.addEventListener("mouseup", finish_drawing)
})