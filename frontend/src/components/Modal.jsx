import { useEffect, useRef } from 'react'
import { X } from 'lucide-react'

export default function Modal({
  children,
  onClose,
  title,
  subtitle,
  icon,
  iconBackground = 'bg-cloud',
}) {
  const dialogRef = useRef(null)

  useEffect(() => {
    const dialog = dialogRef.current
    dialog.showModal()

    return () => {
      dialog.close()
    }
  }, [])

  return (
    <dialog
      ref={dialogRef}
      onCancel={(e) => {
        e.preventDefault()
        onClose()
      }}
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose()
      }}
      aria-labelledby="modal-title"
      className="fixed inset-0 m-auto w-[calc(100%-2rem)]
                 max-w-md max-h-[90vh] overflow-y-auto
                 rounded-3xl bg-white p-7 text-ink shadow-xl
                 backdrop:bg-ink/40 backdrop:backdrop-blur-sm"
    >
      <div className="flex items-center justify-between mb-5">
        <div className={`p-3 rounded-2xl ${iconBackground}`}>
          {icon}
        </div>

        <button
          type="button"
          onClick={onClose}
          aria-label="Close modal"
          className="p-2 rounded-full text-muted
                     hover:bg-cloud transition cursor-pointer"
        >
          <X size={20} />
        </button>
      </div>

      <h2 id="modal-title" className="text-2xl font-extrabold">
        {title}
      </h2>

      <p className="text-sm text-muted mt-1 mb-6">
        {subtitle}
      </p>

      {children}
    </dialog>
  )
}