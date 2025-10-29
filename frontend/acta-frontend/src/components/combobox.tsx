"use client"

import * as React from "react"
import { Check, ChevronsUpDown } from "lucide-react"

import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import {
  Command,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from "@/components/ui/command"
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover"


export function Combobox(
    {label, comboboxValue, setComboboxValue, valuesList}:
    {label: string; comboboxValue: string; setComboboxValue: React.Dispatch<string>; valuesList: string[]}) {
  const [open, setOpen] = React.useState(false)

  return (
    <Popover 
    open={open} 
    onOpenChange={setOpen}
    >
      <PopoverTrigger asChild>
        <Button
          variant="outline"
          role="combobox"
          aria-expanded={open}
          className="justify-between w-full"
        >
          {comboboxValue !== ""
            ? comboboxValue
            : `Sélectionner ${label} ...`}
          <ChevronsUpDown className="opacity-50" />
        </Button>
      </PopoverTrigger>
      <PopoverContent className="p-0">
        <Command>
          <CommandInput placeholder={`Chercher ${label} ...`} className="h-9" />
          <CommandList>
            <CommandEmpty>{`Aucun ${label} trouvé.`}</CommandEmpty>
            <CommandGroup>
              {valuesList.map((value) => (
                <CommandItem
                  key={value}
                  value={value}
                  onSelect={(currentValue) => {
                    setComboboxValue(currentValue === comboboxValue ? "" : currentValue)
                    setOpen(false)
                  }}
                >
                  {value}
                  <Check
                    className={cn(
                      "ml-auto",
                      comboboxValue === value ? "opacity-100" : "opacity-0"
                    )}
                  />
                </CommandItem>
              ))}
            </CommandGroup>
          </CommandList>
        </Command>
      </PopoverContent>
    </Popover>
  )
}
