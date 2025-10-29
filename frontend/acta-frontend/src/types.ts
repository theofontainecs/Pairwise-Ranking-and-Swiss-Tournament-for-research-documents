/**
 * Type definitions for the API
 */

export type Filters = {
    startYear?: string;
    endYear?: string;
    weightingId: number;
    organism: string;
    customWeights: {
        [key: number]: number;
    };
}

export type Criterion = {
    id: number;
    alias: string;
    name: string;
    prompt_system: string;
    prompt_user: string;
};

export type CriterionCreate = {
    alias: string;
    name: string;
    prompt_system: string;
    prompt_user: string;
};

export type CriterionUpdate = {
    alias?: string;
    name?: string;
    prompt_system?: string;
    prompt_user?: string;
};

export type Document = {
    id: number;
    url: string;
    title: string;
    created_at?: string;
    file_type?: string;
};

export type FullDocumentWithScores = {
    metadata: Document;
    publication: Publication;
    average: number;
    scores: Score[];
}


export type ValidationError = {
    loc: (string | number)[];
    msg: string;
    type: string;
};

export type HTTPValidationError = {
    detail?: ValidationError[];
};

export type Publication = {
    id: number;
    original_id: string;
    title?: string;
    year?: number;
    description?: string;
    organisms?: string[];
    publisher?: string;
    authors?: string[];
};

export type CriterionInfo = {
    alias: string;
    name: string;
};

export type Score = {
    score: number;
    criterion: CriterionInfo;
};

export type TestCriterion = {
    id: number;
    criterion_id: number;
    name: string;
    prompt_system: string;
    prompt_user: string;
    creation_date: string;
};

export type TestCriterionCreate = {
    criterion_id: number;
    alias: string;
    name: string;
    prompt_system: string;
    prompt_user: string;
};

export type TestCriterionUpdate = {
    criterion_id?: number;
    alias?: string;
    name?: string;
    prompt_system?: string;
    prompt_user?: string;
};

export type Weight = {
    criterion_id: number;
    weight: number;
};

export type Weighting = {
    id: number;
    name: string;
    weights: Weight[];
};

export type WeightingCreate = {
    name: string;
    weights: Weight[];
};

export type WeightingUpdate = {
    name?: string;
    weights?: Weight[];
};

export type SearchDocument = {
    id: number;
    title: string;
    url: string;
};

export type RankedDocument = {
    document_id: number;
    test_id: number;
    document: {
        id: number;
        title: string;
        url: string;
        created_at: string | null;
        file_type: string;
    };
    score: {
        document_id: number;
        score: number;
        criterion: {
            alias: string;
            name: string;
        };
    };
};