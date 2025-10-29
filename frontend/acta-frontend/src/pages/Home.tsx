import ProfileMenu from "@/components/profile_menu.tsx";
import { Search } from "@/components/ui/search";
import { ClickBadge } from "@/components/click_badge";
import { Criterion, Filters, FullDocumentWithScores, Weight } from "@/types.ts";
import { useEffect, useState, useCallback } from "react";
import { HoverCard, HoverCardContent, HoverCardTrigger } from "@/components/ui/hover-card";
import { DocumentCard } from "@/components/document_card";
import { FilterMenu } from "@/components/filter_menu";
import { TaskMenu } from "@/components/task_menu";
import { PaginationComponent } from "@/components/pagination";
import { Button } from "@/components/ui/button";
import { ExternalLink } from "lucide-react";


function Home() {
    const [documents, setDocuments] = useState<FullDocumentWithScores[]>([]);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [currentPage, setCurrentPage] = useState(1);
    const [searchQuery, setSearchQuery] = useState("");
    const [criteria, setCriteria] = useState<Criterion[]>([]);
    const [displayedCriteriaIds, setDisplayedCriteriaIds] = useState<number[]>([]);
    const [disabledCriteria, setDisabledCriteria] = useState<number[]>([]);
    const [applyFilters, setApplyFilters] = useState<boolean>(false);
    const [totalPages, setTotalPages] = useState(0);

    const [filters, setFilters] = useState<Filters>({
        startYear: "",
        endYear: "",
        weightingId: 1,
        organism: "",
        customWeights: {}
    });

    useEffect(() => {
        const fetchCriteria = async () => {
            const response = await fetch("api/criteria");
            const data = await response.json();
            const sortedCriteria = data.sort((a: Criterion, b: Criterion) =>
                a.alias.localeCompare(b.alias, 'fr', { sensitivity: 'base' })
            );
            setCriteria(sortedCriteria);
        };

        fetchCriteria();
    }, []);

    useEffect(() => {
        const fetchDisplayedCriteriaIds = async () => {
            const response = await fetch(`api/weightings/${filters.weightingId}`);
            const data = await response.json();
            setDisplayedCriteriaIds(data.weights.map((weight: Weight) => weight.criterion_id));
            if (filters.weightingId == 3) {
                setFilters({
                    ...filters,
                    customWeights: data.weights.reduce((acc: { [key: number]: number }, weight: Weight) => {
                        acc[weight.criterion_id] = weight.weight;
                        return acc;
                    }, {})
                });
            }
        };
        fetchDisplayedCriteriaIds();
    }, [filters.weightingId]);

    useEffect(() => {
        const fetchDocuments = async () => {
            setIsLoading(true);
            setError(null);
            try {
                const queryParams = new URLSearchParams();
                queryParams.append("limit", "30");
                queryParams.append("offset", ((currentPage - 1) * 30).toString());
                queryParams.append("weighting_id", filters.weightingId?.toString() ?? "1");
                if (searchQuery) {
                    queryParams.append("query", searchQuery);
                }
                if (filters.startYear) {
                    queryParams.append("start_year", filters.startYear);
                }
                if (filters.endYear) {
                    queryParams.append("end_year", filters.endYear);
                }
                if (filters.organism) {
                    queryParams.append("organisms", filters.organism);
                }
                disabledCriteria.forEach((criterion) => {
                    queryParams.append("disabled_criteria", criterion.toString());
                });
    
                const response = await fetch(
                    `api/documents?${queryParams.toString()}`
                );
                if (!response.ok) {
                    setError("Erreur lors de la récupération des documents.");
                    return;
                }
                const data = await response.json();
                console.log(data.data);
    
                setTotalPages(data.pagination.total);
                setDocuments(data.data);
            } catch (err) {
                setError(err instanceof Error ? err.message : "Une erreur est survenue");
            } finally {
                setIsLoading(false);
            }
        };
        fetchDocuments();
    }, [searchQuery, disabledCriteria, currentPage, filters.weightingId, applyFilters]);

    function debounce<T extends (string | number)[], U>(func: (...args: T) => U, wait: number) {
        let timeout: NodeJS.Timeout;
        return (...args: T) => {
            clearTimeout(timeout);
            timeout = setTimeout(() => func(...args), wait);
        };
    }

    const debouncedFetch = useCallback(
        (query: string) => debounce((query: string) => {
            setSearchQuery(query);
        }, 500)(query),
        []
    );

    const handleSearch = (value: string) => {
        debouncedFetch(value);
    };

    return (
        <div className="bg-background w-full my-4">
            <div className="container mx-auto flex flex-col items-center gap-6">
                <h1 className="text-4xl font-extrabold">Base documentaire ACTA</h1>
                <a href="/test">
                    <Button variant="outline" size="sm" className="bg-blue-500 text-white hover:bg-blue-600 w-70">
                        <ExternalLink size={5}/>
                        Ab-Test
                    </Button>
                </a>
                <Search
                    type="text"
                    placeholder="Rechercher un sujet..."
                    className="w-full"
                    onChange={(e) => handleSearch(e.target.value)}
                />
                <ProfileMenu
                    weightingId={filters.weightingId}
                    setWeightingId={(weightingId: number) => {
                        setFilters({ ...filters, weightingId });
                        setDisabledCriteria([]);
                    }}
                />
                <div className="flex gap-2 w-full justify-center">
          <span className="text-sm text-muted-foreground shrink-0">
            Critères pris en compte :
          </span>
                    <div className="gap-1 flex flex-wrap justify-center">
                        {criteria.filter((criterion) => displayedCriteriaIds.includes(criterion.id))
                            .map((criterion) => (
                                <HoverCard key={criterion.id}>
                                    <ClickBadge
                                        onClick={() => disabledCriteria.includes(criterion.id) ?
                                            setDisabledCriteria(disabledCriteria.filter((c) => c !== criterion.id)) :
                                            setDisabledCriteria([...disabledCriteria, criterion.id])}
                                        active={!disabledCriteria.includes(criterion.id)}
                                    >
                                        <HoverCardTrigger>
                                            {criterion.alias.replaceAll("_", " ").charAt(0).toUpperCase() +
                                                criterion.alias.replaceAll("_", " ").slice(1)}
                                        </HoverCardTrigger>
                                    </ClickBadge>
                                    <HoverCardContent className="w-2xl">
                                        <h3 className="text-lg font-bold text-center">{criterion.name}</h3>
                                        <p><span className="font-bold">prompt system :</span> {criterion.prompt_system}
                                        </p>
                                        <br/>
                                        <p><span className="font-bold">prompt user :</span> {criterion.prompt_user}</p>
                                    </HoverCardContent>
                                </HoverCard>
                            ))}
                    </div>
                </div>
                <FilterMenu filters={filters} setFilters={setFilters} criteria={criteria}
                            displayedCriteriaIds={displayedCriteriaIds} applyFilters={applyFilters}
                            setApplyFilters={setApplyFilters} disabledCriteria={disabledCriteria}/>
                <TaskMenu/>
                <PaginationComponent currentPage={currentPage} setCurrentPage={setCurrentPage} totalPages={totalPages}/>
                {isLoading ? (
                    <div>Chargement des documents...</div>
                ) : error ? (
                    <div className="text-red-500">{error}</div>
                ) : (
                    documents.map((doc) => (
                        <DocumentCard key={doc.metadata.id} document={doc}/>
                    ))
                )}
                <PaginationComponent currentPage={currentPage} setCurrentPage={setCurrentPage} totalPages={totalPages}/>
            </div>
        </div>
    );
}

export default Home;
