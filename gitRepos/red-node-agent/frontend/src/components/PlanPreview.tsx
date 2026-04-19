import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"

interface PlanPreviewProps {
  steps: string[]
  estimatedTime: string
  notes: string
  onConfirm: () => void
  onCancel: () => void
}

export function PlanPreview({ steps, estimatedTime, notes, onConfirm, onCancel }: PlanPreviewProps) {
  return (
    <Card className="p-4 space-y-4">
      <div className="flex justify-between items-center">
        <h3 className="font-bold">📋 执行计划</h3>
        <span className="text-sm text-muted-foreground">预计 {estimatedTime}</span>
      </div>

      <ol className="list-decimal list-inside space-y-1">
        {steps.map((step, i) => (
          <li key={i}>{step}</li>
        ))}
      </ol>

      {notes && (
        <p className="text-sm text-muted-foreground italic">💡 {notes}</p>
      )}

      <div className="flex gap-2">
        <Button onClick={onConfirm}>确认执行</Button>
        <Button variant="outline" onClick={onCancel}>取消</Button>
      </div>
    </Card>
  )
}