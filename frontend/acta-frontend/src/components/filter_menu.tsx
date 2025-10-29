import { Criterion, Filters, Weight } from "@/types.ts";
import { ChevronsUpDown } from "lucide-react";
import React, { useEffect, useState } from "react";
import { Button } from "./ui/button";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "./ui/collapsible";
import { Slider } from "@/components/ui/slider";
import { Input } from "./ui/input";
import { Combobox } from "@/components/combobox";


export function FilterMenu({
    filters, setFilters, criteria, displayedCriteriaIds, applyFilters, setApplyFilters, disabledCriteria
}: {
    filters: Filters;
    setFilters: React.Dispatch<Filters>;
    criteria: Criterion[];
    displayedCriteriaIds: number[];
    applyFilters: boolean;
    setApplyFilters: React.Dispatch<boolean>;
    disabledCriteria: number[];
}) {
    const [organismList, setOrganismList] = useState([""]);

    useEffect(() => {
        const fetchOrganisms = async () => {
            const response = await fetch("/api/tags/organisms");
            const data = await response.json();
            setOrganismList(data);
        };
        fetchOrganisms();
    }, []);

    const handleApplyFilters = async () => {
        if (filters.weightingId === 3) {
            try {
                const response = await fetch(`/api/weightings/${filters.weightingId}`);
                const currentWeights: Weight[] = await response.json().then((data) => data.weights);

                const weightsChanged = currentWeights.filter(
                    (weight) => weight.weight !== filters.customWeights[weight.criterion_id]);

                if (weightsChanged.length > 0) {
                    const body = {
                        name: "Personnalisé",
                        weights: criteria.filter((criterion) => displayedCriteriaIds.includes(criterion.id))
                            .map((criterion) => ({
                                criterion_id: criterion.id,
                                weight: filters.customWeights[criterion.id]
                            }))
                    };

                    await fetch(`/api/weightings/3`, {
                        method: 'PATCH',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify(body),
                    });
                }
            } catch (error) {
                console.error('Error updating weights:', error);
            }
        }
        setApplyFilters(!applyFilters);
    };


    return (
        <Collapsible className="w-full mx-auto">
            <div className="w-full flex items-center justify-between p-2 border-b">
                <span className="text-lg font-bold">Filtres de recherche</span>
                <CollapsibleTrigger asChild>
                    <Button variant="ghost" size="sm" className="cursor-pointer">
                        <ChevronsUpDown className="h-5 w-5"/>
                    </Button>
                </CollapsibleTrigger>
            </div>
            <CollapsibleContent className="p-2 border-b flex flex-col gap-2">
                <div className="grid grid-cols-2 gap-10 w-full text-sm px-6">
                    <div className="grid grid-cols-3 gap-2 items-center">
                        <span className="shrink-0 font-bold text-center">Années</span>
                        <Input
                            type="number"
                            placeholder="Début"
                            className="w-full"
                            value={filters.startYear}
                            onChange={(e) =>
                                setFilters({
                                    ...filters,
                                    startYear: e.target.value,
                                })
                            }
                        />
                        <Input
                            type="number"
                            placeholder="Fin"
                            className="w-full"
                            value={filters.endYear}
                            onChange={(e) =>
                                setFilters({
                                    ...filters,
                                    endYear: e.target.value,
                                })
                            }
                        />
                        <span className="shrink-0 font-bold text-center">Organismes</span>
                        <div className="col-span-2">
                            <Combobox 
                            label="organisme" 
                            comboboxValue={filters.organism} 
                            setComboboxValue={(newVal:string)=>{setFilters({...filters, organism: newVal})}}
                            valuesList={organismList} />
                        </div>
                        {filters.weightingId == 3 &&
                            <>
                            <span className="text-lg font-bold col-span-2 text-center">
                                Pondération des critères
                            </span>
                                <span/>
                                {criteria.filter((criterion) => displayedCriteriaIds.includes(criterion.id) &&
                                    !disabledCriteria.includes(criterion.id)).map((criterion) => (
                                    <React.Fragment key={criterion.id}>
                                        <span key={criterion.id + "name"}>{criterion.alias.replaceAll("_", " ")
                                                .charAt(0).toUpperCase() +
                                            criterion.alias.replaceAll("_", " ").slice(1)}</span>
                                        <div className="col-span-2 flex gap-2">
                                            <Slider
                                                min={1}
                                                max={10}
                                                step={1}
                                                defaultValue={[filters.customWeights[criterion.id]]}
                                                className="col-span-2"
                                                onValueChange={(value) => {
                                                    setFilters({
                                                        ...filters,
                                                        customWeights: {
                                                            ...filters.customWeights,
                                                            [criterion.id]: value[0]
                                                        }
                                                    });
                                                }}
                                            />
                                            <span className="text-sm w-10">{filters.customWeights[criterion.id]}</span>
                                        </div>
                                    </React.Fragment>
                                ))}
                            </>
                        }
                    </div>
                    <div className="grid grid-cols-3 gap-2 items-center">
                        <Button
                            size="sm"
                            className="col-span-3 cursor-pointer"
                            onClick={handleApplyFilters}
                        >
                            Appliquer les filtres
                        </Button>
                    </div>
                </div>
            </CollapsibleContent>
        </Collapsible>
    );
}
