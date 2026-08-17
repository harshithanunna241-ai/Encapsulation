import { LightningElement, wire } from 'lwc';
import collectOrgOpportunities from '@salesforce/apex/OrgRecordCollectorHandler.collectOrgOpportunities';

const COLUMNS = [
    {
        label: 'Opportunity Name',
        fieldName: 'recordUrl',
        type: 'url',
        typeAttributes: { label: { fieldName: 'Name' }, target: '_blank' }
    },
    { label: 'Stage', fieldName: 'StageName' },
    { label: 'Amount', fieldName: 'Amount', type: 'currency' },
    { label: 'Close Date', fieldName: 'CloseDate', type: 'date' },
    { label: 'Account', fieldName: 'accountName' }
];

export default class OpportunityRecordList extends LightningElement {
    columns = COLUMNS;
    searchKey = '';
    error;
    records = [];
    selectedRecord;

    @wire(collectOrgOpportunities)
    wiredOpportunities({ data, error }) {
        if (data) {
            this.records = data.map((row) => ({
                ...row,
                recordUrl: '/' + row.Id,
                accountName: row.Account ? row.Account.Name : ''
            }));
            this.error = undefined;
        } else if (error) {
            this.records = [];
            this.error = this.reduceError(error);
        }
    }

    get filteredRecords() {
        const key = this.searchKey.toLowerCase();
        if (!key) {
            return this.records;
        }
        return this.records.filter((row) =>
            [row.Name, row.StageName, row.accountName]
                .filter(Boolean)
                .some((value) => String(value).toLowerCase().includes(key))
        );
    }

    get recordCount() {
        return this.filteredRecords.length;
    }

    handleSearch(event) {
        this.searchKey = event.target.value;
    }

    handleRowSelection(event) {
        const selectedRows = event.detail.selectedRows;
        this.selectedRecord = selectedRows.length ? selectedRows[0] : undefined;
    }

    get selectedSubtitle() {
        if (!this.selectedRecord) {
            return '';
        }
        return [this.selectedRecord.StageName, this.selectedRecord.accountName]
            .filter(Boolean)
            .join(' • ');
    }

    reduceError(error) {
        if (Array.isArray(error.body)) {
            return error.body.map((e) => e.message).join(', ');
        }
        if (error.body && error.body.message) {
            return error.body.message;
        }
        return error.message || 'Unable to load Opportunity records.';
    }
}
